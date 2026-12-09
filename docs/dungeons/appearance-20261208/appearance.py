"""Strict shared-definition migration, complete row and typed cache checks."""
import hashlib
import json
import mmap
import re
import struct

FIELDS = ('icon', 'material', 'idfile')


def plan():
    from dungeon_catalog import appearance_rewards as items, original_rewards
    from chapterhouse_content import compile_rows as vigil
    from warhelm_content import compile_rows as compact
    before = {r['id']:r['values'] for r in original_rewards()}
    after = {r['id']:r['values'] for r in items()}
    assert before.keys() == after.keys() == set(range(960000,960426))
    for compiler, ident in ((vigil,961011),(compact,961031)):
        row, = (r for r in compiler()['items'] if r['id']==ident)
        before[ident] = dict(row, icon=535)
        after[ident] = row
    rows = []
    for ident, old in before.items():
        new = after[ident]
        assert old.keys()==new.keys()
        changed = {k for k in old if old[k]!=new[k]}
        assert changed <= set(FIELDS)
        if changed:
            rows.append(dict(id=ident, name=old['Name'], slots=old['slots'], kind=old['itemtype'],
                             before=[old[k] for k in FIELDS], after=[new[k] for k in FIELDS]))
    assert len(rows)==228
    return rows


def statement(rows, reverse=False):
    values = []
    for row in rows:
        a,b = (row['after'],row['before']) if reverse else (row['before'],row['after'])
        assert all(re.fullmatch('IT[0-9]+',x[2]) for x in (a,b))
        values.append("(%d,0x%s,%d,%d,%d,%d,'%s',%d,%d,'%s')" %
                      (row['id'],row['name'].encode().hex(),row['slots'],row['kind'],*a,*b))
    count = len(rows)
    join = 'items i JOIN nc_art d ON i.id=d.id'
    identity = 'BINARY i.Name=d.title AND i.slots=d.sl AND i.itemtype=d.kind AND i.herosforgemodel=0 AND i.elitematerial=0 AND i.color=0'
    def matches(side):
        return f'({identity} AND i.icon=d.{side}i AND i.material=d.{side}m AND BINARY i.idfile=d.{side}f)'
    return f"""CREATE TEMPORARY TABLE nc_art (id INT PRIMARY KEY,title VARBINARY(128),sl INT,kind INT,
 ai INT,am INT,af VARBINARY(32),bi INT,bm INT,bf VARBINARY(32)) ENGINE=InnoDB;
INSERT INTO nc_art VALUES {','.join(values)};
DELIMITER //
BEGIN NOT ATOMIC
 DECLARE n,old_count,new_count INT;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 SELECT COUNT(*),SUM({matches('a')}),SUM({matches('b')})
 INTO n,old_count,new_count FROM {join} FOR UPDATE;
 IF n<>{count} OR NOT (COALESCE(old_count,0)={count} OR COALESCE(new_count,0)={count}) THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Dungeon appearance preimage drift';
 END IF;
 IF old_count={count} THEN
  UPDATE {join} SET i.icon=d.bi,i.material=d.bm,i.idfile=d.bf WHERE {matches('a')};
  IF ROW_COUNT()<>{count} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete update'; END IF;
 END IF;
 IF (SELECT COUNT(*) FROM {join} WHERE {matches('b')})<>{count} THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Dungeon appearance afterimage drift';
 END IF;
 COMMIT;
END//
DELIMITER ;
DROP TEMPORARY TABLE nc_art;
"""


class Policy:
    def __init__(self, path):
        rows = json.loads(path.read_bytes())
        self.rows = {r['id']:r for r in rows}
        self.ids = sorted(self.rows)
        assert len(self.ids)==len(rows)==228

    def verify(self, sql, state):
        assert state in ('before','after')
        ids = ','.join(map(str,self.ids))
        actual = sql(f'SELECT id,icon,material,idfile FROM items WHERE id IN ({ids}) ORDER BY id;')
        expected = ['\t'.join(map(str,[key,*self.rows[key][state]])) for key in self.ids]
        assert actual.splitlines()==expected, 'Appearance mismatch'
        schema = sql('SHOW COLUMNS FROM items;')
        cols = [line.split('\t')[0] for line in schema.splitlines()]
        assert set(FIELDS)<=set(cols) and all(re.fullmatch('[a-zA-Z0-9_]+',k) for k in cols)
        terms = []
        for k in cols:
            v = f'CAST(i.`{k}` AS CHAR CHARACTER SET utf8mb4)'
            if k in FIELDS:
                v = f'IF(i.id IN ({ids}),NULL,{v})'
            terms.append("IFNULL(HEX("+v+"),'NULL')")
        result = sql("SET SESSION max_session_mem_used=134217728; SELECT i.id,SHA2(CONCAT_WS('|',"+
                     ','.join(terms)+"),256) FROM items i ORDER BY i.id;")
        return dict(records=result.count('\n')+1, changed=len(self.ids),
                    preserved_sha256=hashlib.sha256((schema+'\n'+result).encode()).hexdigest())


def cache_check(old, new, layout, policy, reverse=False):
    """Require byte identity outside the reviewed native fields, including the index."""
    size = layout['size']
    with old.open('rb') as a, new.open('rb') as b, mmap.mmap(a.fileno(),0,access=mmap.ACCESS_READ) as left, mmap.mmap(b.fileno(),0,access=mmap.ACCESS_READ) as right:
        payload,slots,capacity,used = struct.unpack_from('<4I',left)
        assert len(left)==len(right)==payload+8==20+4*slots+size*capacity
        ranges = []
        for key,r in policy.rows.items():
            assert key<slots
            index = struct.unpack_from('<I',left,16+key*4)[0]
            assert index<used
            base = 16+slots*4+size*index
            assert struct.unpack_from('<I',left,base+layout['ID'])[0]==key
            for field,oldval,newval in zip(FIELDS,r['before'],r['after'],strict=True):
                if oldval==newval:
                    continue
                offset,width = layout['fields'][field]
                assert 0<=offset<offset+width<=size
                def encode(x):
                    if field=='idfile':
                        assert len(x)<width
                        return x.encode().ljust(width,b'\0')
                    return x.to_bytes(width,'little')
                ranges.append((base+offset,encode(oldval),encode(newval)))
        def compare(start,end):
            for i in range(start,end,4*1024*1024):
                stop=min(i+4*1024*1024,end)
                assert left[i:stop]==right[i:stop], ('Unrelated cache delta',i,stop)
        cursor=0
        for pos,src,dst in sorted(ranges):
            if reverse:
                src,dst=dst,src
            assert pos>=cursor
            compare(cursor,pos)
            cursor=pos+len(src)
            assert left[pos:cursor]==src and right[pos:cursor]==dst, ('Graphic mismatch',pos)
        compare(cursor,len(left))
        return dict(records=used,changed=len(policy.ids),unchanged=used-len(policy.ids),
                    items_sha256=hashlib.sha256(right).hexdigest())
