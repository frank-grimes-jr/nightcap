"""Relocatable ELF64 function comparison; never equates arbitrary changed code."""
import struct,hashlib,re,json
from pathlib import Path

def read(path):
 b=Path(path).read_bytes();h=struct.unpack_from('<16sHHIQQQIHHHHHH',b);assert h[0][:6]==b'\x7fELF\x02\x01'
 sections=[struct.unpack_from('<IIQQQQIIQQ',b,h[6]+i*h[11]) for i in range(h[12])];st=sections[h[13]];strings=b[st[4]:st[4]+st[5]]
 def z(data,i):return data[i:data.index(b'\0',i)].decode(errors='replace')
 names=[z(strings,s[0]) for s in sections]
 s=next(s for s in sections if s[1]==2);ss=sections[s[6]];stab=b[ss[4]:ss[4]+ss[5]];syms=[]
 for i in range(0,s[5],s[9]):
  q=struct.unpack_from('<IBBHQQ',b,s[4]+i);syms.append((z(stab,q[0]),q[1]&15,q[3],q[4],q[5]))
 def data(sec,start,size):
  s=sections[sec];return b[s[4]+start:s[4]+start+size]
 def canonical(sym,add,typ):
  name,kind,sec,start,size=sym
  if name.startswith('.LCPI') or name.startswith('.L.str'):
   width=size or (16 if 'cst16' in names[sec] else 8 if 'cst8' in names[sec] else 4)
   return ('constant',hashlib.sha256(data(sec,start,width)).hexdigest(),add,width)
  if kind==3:
   point=start+add+(4 if typ in (2,4) else 0)
   objects=[s for s in syms if s[2]==sec and s[4] and s[3]<=point<s[3]+s[4] and s[1] in (1,2)]
   if objects:
    chosen=min(objects,key=lambda s:s[4]);n=chosen[0]
    n=re.sub(r'(__cxx_global_var_init)\.\d+',r'\1',n)
    if n.startswith('_ZTI'):n=re.sub(r'\$_\d+',r'$_lambda',n)
    return ('object',n,point-chosen[3])
   if names[sec]=='.rodata':
    entries=[]
    for i in range(4):
     entry=next((r for r in rel.get(sec,[]) if r[0]==point+i*4 and r[1]==2),None)
     if entry is None:break
     _,_,dest_sym,dest_add=entry;target=dest_sym[3]+dest_add-i*4
     parent=next((s for s in syms if s[1]==2 and s[2]==dest_sym[2] and s[3]<=target<s[3]+s[4]),None)
     if parent is None:break
     raw=bytearray(data(parent[2],parent[3],parent[4]))
     for rp,rt,_,_ in rel.get(parent[2],[]):
      if parent[3]<=rp<parent[3]+parent[4]:raw[rp-parent[3]:rp-parent[3]+(8 if rt==1 else 4)]=b'\0'*(8 if rt==1 else 4)
     entries.append((hashlib.sha256(raw).hexdigest(),target-parent[3]))
    if len(entries)==4:return ('switch4',entries)
   return ('section',names[sec],add)
  name=re.sub(r'(__cxx_global_var_init)\.\d+',r'\1',name)
  return ('symbol',name,add)
 rel={}
 for s in sections:
  if s[1]!=4:continue
  for i in range(0,s[5],s[9]):
   pos,info,add=struct.unpack_from('<QQq',b,s[4]+i);rel.setdefault(s[7],[]).append((pos,info&0xffffffff,syms[info>>32],add))
 funcs={}
 for name,kind,sec,start,size in syms:
  if kind!=2 or not size or sec>=len(sections):continue
  raw=bytearray(data(sec,start,size));rr=[]
  for pos,typ,sym,add in rel.get(sec,[]):
   if start<=pos<start+size:
    width=8 if typ==1 else 4;raw[pos-start:pos-start+width]=b'\0'*width;rr.append((pos-start,typ,canonical(sym,add,typ)))
  funcs[name]=dict(code=hashlib.sha256(raw).hexdigest(),relocations=rr,size=size)
 return funcs

def compare(a,b):
 old,new=read(a),read(b);exact=[];different={}
 for name,v in old.items():
  match=next((n for n,w in new.items() if v==w),None)
  if match is None:match=name if name in new else None
  if match and v==new[match]:exact.append([name,match]);continue
  if not match:different[name]=dict(missing=True);continue
  w=new[match];different[name]=dict(same_code=v['code']==w['code'],sizes=[v['size'],w['size']],same_relocation_stream=[r[1:] for r in v['relocations']]==[r[1:] for r in w['relocations']],relocation_count=[len(v['relocations']),len(w['relocations'])],first_relocation_differences=[(x,y) for x,y in zip(v['relocations'],w['relocations']) if x!=y][:8])
 return dict(old_count=len(old),new_count=len(new),exact_count=len(exact),exact=exact,different=different)
if __name__=='__main__':
 import sys
 print(json.dumps(compare(sys.argv[1],sys.argv[2]),indent=2))
