"""Pinned whole-row item verification and exact ItemData byte comparison."""
import hashlib
import json
import mmap
import re
import struct

FIELDS={'hp':'HP','mana':'Mana','healamt':'HealAmt','spelldmg':'SpellDmg','heroic_str':'HeroicStr'}

def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def row_hash(row,columns):
    return hashlib.sha256('|'.join('NULL' if row[c] is None else str(row[c]).encode().hex().upper() for c in columns).encode()).hexdigest()

class Policy:
    def __init__(self,path):
        self.data=json.loads(path.read_bytes());d=self.data
        keys=set(d['policy']);assert keys and keys==set(d['before'])==set(d['after'])
        self.columns=sorted(next(iter(d['before'].values())))
        assert all(re.fullmatch('[A-Za-z_][A-Za-z0-9_]*',c) for c in self.columns)
        self.ids=sorted(map(int,keys));assert len(self.ids)==len(keys) and all(i>0 for i in self.ids)
        for key in keys:
            a,b=d['before'][key],d['after'][key]
            assert set(a)==set(b)==set(self.columns) and a['id']==b['id']==int(key)
            delta={f:b[f] for f in a if a[f]!=b[f]}
            assert delta==d['policy'][key] and set(delta)<=FIELDS.keys() and delta
            assert all(type(v) is int and 0<=v<=2147483647 and v>=int(a[f]) and v%5==0 for f,v in delta.items())

    def verify(self,sql,state,db='peq'):
        assert state in ('before','after','either')
        # Same canonical full-row hash as the reviewed migration compiler.
        expression="SHA2(CONCAT_WS('|',"+','.join("IFNULL(HEX(CAST(`"+c+"` AS CHAR CHARACTER SET utf8mb4)),'NULL')" for c in self.columns)+'),256)'
        query="SET NAMES utf8mb4; SELECT id,"+expression+' FROM items WHERE id IN ('+','.join(map(str,self.ids))+') ORDER BY id;'
        rows=sql(query,db).strip().splitlines();actual={}
        for row in rows:
            ident,pin=row.split('\t');assert int(ident) not in actual;actual[int(ident)]=pin
        assert set(actual)==set(self.ids),'Missing item identity'
        for ident,pin in actual.items():
            states=('before','after') if state=='either' else (state,)
            assert pin in {row_hash(self.data[s][str(ident)],self.columns) for s in states},f'Full item {state} drift: {ident}'
        return len(actual)

def cache_check(old,new,layout,policy,reverse=False):
    assert set(FIELDS.values())<=layout.keys()
    size,ident=layout['size'],layout['ID']
    assert size>0 and 0<=ident<=size-4
    offsets=[layout[f] for f in FIELDS.values()]
    assert len(set(offsets))==5 and all(0<=p<=size-4 for p in offsets)
    assert all(abs(a-b)>=4 for n,a in enumerate(offsets) for b in offsets[n+1:])
    def info(buf):
        payload,slots,capacity,used=struct.unpack_from('<IIII',buf)
        assert len(buf)==payload+8==20+slots*4+size*capacity and used<=capacity
        return slots,used
    def row(buf,slots,used,i):
        idx=struct.unpack_from('<I',buf,16+i*4)[0]
        if idx>=used:return None
        pos=16+slots*4+size*idx
        assert struct.unpack_from('<I',buf,pos+ident)[0]==i
        return buf[pos:pos+size]
    owned=set(policy.ids)
    d=policy.data;left_state,right_state=('after','before') if reverse else ('before','after')
    with old.open('rb') as f,new.open('rb') as g,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as x,mmap.mmap(g.fileno(),0,access=mmap.ACCESS_READ) as y:
        xs,xc=info(x);ys,yc=info(y);assert (xs,xc)==(ys,yc)
        seen=set();present=0
        for i in range(xs):
            left,right=row(x,xs,xc,i),row(y,ys,yc,i)
            if left is not None:present+=1
            if i in owned:
                assert left is not None and right is not None,f'Missing cache row {i}'
                expected=bytearray(left);key=str(i)
                for field in d['policy'][key]:
                    offset=layout[FIELDS[field]]
                    assert struct.unpack_from('<i',left,offset)[0]==int(d[left_state][key][field]),f'Cache preimage {i}/{field}'
                    struct.pack_into('<i',expected,offset,int(d[right_state][key][field]))
                assert right==expected,f'Unexpected cache byte {i}'
                seen.add(i)
            else:assert left==right,f'Unrelated cache row {i}'
        assert seen==set(policy.ids) and present==xc
        return dict(records=xc,changed=len(seen),unchanged=xc-len(seen),items_sha256=sha(new))
