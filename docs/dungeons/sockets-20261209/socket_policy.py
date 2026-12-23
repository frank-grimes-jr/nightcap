"""Verified forward and inverse SQL for visible dungeon sockets only."""
import hashlib
import json
import mmap
import re
import struct

FIELDS = tuple(f'augslot{i}{suffix}' for i in range(1, 4) for suffix in ('type', 'visible'))
COUNT = 390


def plan():
    from dungeon_catalog import appearance_rewards, socket_rewards as items
    from dungeon_sockets import MINIBOSSES
    from chapterhouse_content import compile_rows as vigil
    from warhelm_content import compile_rows as compact
    before = {r['id']:r['values'] for r in appearance_rewards()}
    after = {r['id']:r['values'] for r in items()}
    assert before.keys()==after.keys()==set(range(960000,960426))
    for compiler in (vigil,compact):
        for r in compiler()['items']:
            if r['id'] in MINIBOSSES:
                before[r['id']] = dict(r, **dict.fromkeys(FIELDS,0))
                after[r['id']] = r
    assert len(after)==432
    rows=[]
    for ident,old in before.items():
        new=after[ident]
        assert old.keys()==new.keys()
        changed={k for k,v in new.items() if v!=old[k]}
        assert changed<=set(FIELDS)
        if not changed:
            assert new['itemclass']==1 and not new['slots']
            continue
        assert not old['itemclass'] and not old['augtype'] and old['slots']
        assert not any(old[k] for k in old if k.startswith('augslot'))
        values=[new[k] for k in FIELDS]
        assert values in ([4,1,20,1,0,0],[7,1,0,0,0,0],[7,1,21,1,0,0],[7,1,21,1,22,1])
        rows.append(dict(id=ident,name=old['Name'],slots=old['slots'],kind=old['itemtype'],
                         before=[0]*len(FIELDS),after=values))
    assert len(rows)==COUNT
    return rows


def statement(rows, reverse=False):
    assert len(rows)==len({r['id'] for r in rows})==COUNT
    values=[]
    for row in rows:
        a,b=(row['after'],row['before']) if reverse else (row['before'],row['after'])
        nums=[row['slots'],row['kind'],*a,*b]
        assert all(type(n)==int and n>=0 for n in [row['id'],*nums])
        values.append(f"({row['id']},0x{row['name'].encode().hex()},"+','.join(map(str,nums))+')')
    columns=','.join(f'{side}{n} INT' for side in 'ab' for n in range(len(FIELDS)))
    join='items i JOIN nc_sockets d ON i.id=d.id'
    unused=[f'augslot{i}{s}' for i in range(1,7) for s in ('type','visible','unk2') if f'augslot{i}{s}' not in FIELDS]
    identity='BINARY i.Name=d.title AND i.slots=d.sl AND i.itemtype=d.kind AND i.itemclass=0 AND i.augtype=0'
    identity+=''.join(f' AND i.{f}=0' for f in unused)
    def matches(side):
        return '('+identity+''.join(f' AND i.{f}=d.{side}{n}' for n,f in enumerate(FIELDS))+')'
    assignments=','.join(f'i.{f}=d.b{n}' for n,f in enumerate(FIELDS))
    return f"""CREATE TEMPORARY TABLE nc_sockets (id INT PRIMARY KEY,title VARBINARY(128),
 sl INT,kind INT,{columns}) ENGINE=InnoDB;
INSERT INTO nc_sockets VALUES {','.join(values)};
DELIMITER //
BEGIN NOT ATOMIC
 DECLARE n,old_count,new_count INT;
 DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; RESIGNAL; END;
 START TRANSACTION;
 SELECT COUNT(*),SUM({matches('a')}),SUM({matches('b')})
 INTO n,old_count,new_count FROM {join} FOR UPDATE;
 IF n<>{COUNT} OR NOT (COALESCE(old_count,0)={COUNT} OR COALESCE(new_count,0)={COUNT}) THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Dungeon socket preimage drift';
 END IF;
 IF old_count={COUNT} THEN
  UPDATE {join} SET {assignments} WHERE {matches('a')};
  IF ROW_COUNT()<>{COUNT} THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Incomplete update'; END IF;
 END IF;
 IF (SELECT COUNT(*) FROM {join} WHERE {matches('b')})<>{COUNT} THEN
  SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='Dungeon socket afterimage drift';
 END IF;
 COMMIT;
END//
DELIMITER ;
DROP TEMPORARY TABLE nc_sockets;
"""


class Policy:
    def __init__(self, path):
        rows = json.loads(path.read_bytes())
        self.rows = {r['id']:r for r in rows}
        self.ids = sorted(self.rows)
        assert len(self.ids)==len(rows)==COUNT

    def verify(self, sql, state):
        assert state in ('before','after')
        ids = ','.join(map(str,self.ids))
        actual = sql(f'SELECT id,{",".join(FIELDS)} FROM items WHERE id IN ({ids}) ORDER BY id;')
        expected = ['\t'.join(map(str,[key,*self.rows[key][state]])) for key in self.ids]
        assert actual.splitlines()==expected, 'Socket mismatch'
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
            assert left[pos:cursor]==src and right[pos:cursor]==dst, ('Socket mismatch',pos)
        compare(cursor,len(left))
        return dict(records=used,changed=len(policy.ids),unchanged=used-len(policy.ids),
                    items_sha256=hashlib.sha256(right).hexdigest())
