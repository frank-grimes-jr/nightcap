# Loaded only by GDB at main, before any configuration/database work.
import gdb,json,struct,hashlib,re
from pathlib import Path
binary=Path(gdb.current_progspace().filename);b=binary.read_bytes();h=struct.unpack_from('<16sHHIQQQIHHHHHH',b);ss=[struct.unpack_from('<IIQQQQIIQQ',b,h[6]+i*h[11]) for i in range(h[12])];s=next(s for s in ss if s[1]==2);st=ss[s[6]];strings=b[st[4]:st[4]+st[5]];file='';symbols={};main=None
shared={'ConnectingOpcodes','_ZGVZN11RuleManager8InstanceEvE5rules','_ZZN11RuleManager8InstanceEvE5rules','_Z24DIAWIND_RESPONSE_ONE_KEYB5cxx11','_Z24DIAWIND_RESPONSE_TWO_KEYB5cxx11','_ZGV24DIAWIND_RESPONSE_ONE_KEYB5cxx11','_ZGV24DIAWIND_RESPONSE_TWO_KEYB5cxx11'}
units=['aa.cpp','attack.cpp','client_packet.cpp','client_process.cpp','effects.cpp','exp.cpp','task_client_state.cpp','zoning.cpp']
for i in range(0,s[5],s[9]):
 n,info,other,section,value,size=struct.unpack_from('<IBBHQQ',b,s[4]+i);name=strings[n:strings.index(b'\0',n)].decode(errors='replace');kind=info&15
 if kind==4:file=name
 if name=='main' and kind==2:main=value
 if name in shared and kind==1 and section and size:symbols[('__shared__',name)]=(value,size,section)
 if file in units and kind==1 and section and size and not name.startswith(('_ZTI','_ZTS','.')):symbols[(file,name)]=(value,size,section)
assert main is not None
assert int(gdb.parse_and_eval('$pc'))==int(gdb.parse_and_eval('(void*)&main')), 'Not stopped at main entry'
bias=int(gdb.parse_and_eval('(void*)&main'))-main;process=gdb.selected_inferior()
rule_layout=json.loads(Path('/tmp/nightcap-personal-progression-rule-layout.json').read_text())
map_types=json.loads(Path('/tmp/nightcap-personal-progression-static-map-types.json').read_text())
def memory(p,n):return bytes(process.read_memory(p,n))
def u64(p):return struct.unpack('<Q',memory(p,8))[0]
def cstring(p):
 data=bytearray()
 for i in range(65536):
  c=memory(p+i,1)
  if c==b'\0':return data.hex()
  data+=c
 raise ValueError('unbounded C string')
def string(p):
 ptr,length=u64(p),u64(p+8);assert length<1048576
 return memory(ptr,length).hex()
def pair_types(t):
 inner=t[t.index('<')+1:t.rindex('>')];depth=0
 for i,c in enumerate(inner):
  if c=='<':depth+=1
  elif c=='>':depth-=1
  elif c==',' and depth==0:return inner[:i].strip(),inner[i+1:].strip()
 raise ValueError('unsupported pair')
def layout(t):
 t=t.strip()
 if t=='std::string':return 32,8
 if t in ['uint8','uint16','uint32','int']:
  n={'uint8':1,'uint16':2,'uint32':4,'int':4}[t];return n,n
 if t.startswith('std::pair<'):
  a,b=pair_types(t);sa,aa=layout(a);sb,ab=layout(b);align=max(aa,ab);size=((sa+ab-1)//ab)*ab+sb;return ((size+align-1)//align)*align,align
 raise ValueError(t)
def decode(p,t):
 t=t.strip()
 if t=='std::string':return string(p)
 if t.startswith('std::pair<'):
  a,b=pair_types(t);sa,aa=layout(a);sb,ab=layout(b);return [decode(p,a),decode(p+((sa+ab-1)//ab)*ab,b)]
 size,_=layout(t);return int.from_bytes(memory(p,size),'little',signed=t=='int')
def map_value(p,types):
 key_type,value_type=pair_types('std::pair<'+types+'>');ks,ka=layout(key_type);vs,va=layout(value_type);value_offset=((ks+va-1)//va)*va
 count=u64(p+40);assert count<100000
 root=u64(p+16);seen=set();rows=[]
 def visit(node):
  if not node:return
  assert node not in seen;seen.add(node);visit(u64(node+16))
  rows.append([decode(node+32,key_type),decode(node+32+value_offset,value_type)]);visit(u64(node+24))
 visit(root);assert len(rows)==count
 return rows
result={};errors={};kinds={}
for (file,name),(value,size,section) in symbols.items():
 key=file+':'+name;p=bias+value
 try:
  if name=='ConnectingOpcodes':
   assert u64(p+40)==0 and u64(p+16)==0 and u64(p+24)==p+8 and u64(p+32)==p+8
   data=[];kind='empty-map<unsigned,member-function>'
  elif name=='_ZZN11RuleManager8InstanceEvE5rules':
   assert size==rule_layout['size'];data={'active':decode(p+rule_layout['active'],'int'),'name':string(p+rule_layout['name'])}
   for field in ['ints','reals','bools']:
    offset,count=rule_layout[field];data[field]=[memory(p+offset+i*4,4).hex() for i in range(count)]
   offset,count=rule_layout['strings'];data['strings']=[string(p+offset+i*32) for i in range(count)];kind='typed-RuleManager'
  elif name in shared and name.startswith('_ZGV'):
   assert size==8;data=u64(p);assert data==1;kind='initialized-C++-guard'
  elif size==48 and not name.startswith('_ZZ'):
   types=map_types[name]['types'];data=map_value(p,types);kind='map<'+types+'>'
  elif size%32==0 and 'B5cxx11' in name:
   data=[string(p+i) for i in range(0,size,32)];kind='string' if size==32 else 'string-array'
  elif name=='_ZN11PlayerEventL9EventNameE':
   data=[cstring(u64(p+i)) for i in range(0,size,8)];kind='cstring-pointer-array'
  else:
   raw=memory(p,size)
   if not (ss[section][2]&1):kind='immutable-constant-table'
   else:
    assert raw==b'\0'*size,'Nontrivial mutable raw storage';kind='zero-lazy-storage-or-ios-sentinel'
   data=raw.hex()
  normalized=json.dumps(data,sort_keys=True,separators=(',',':')).encode();result[key]=hashlib.sha256(normalized).hexdigest();kinds[key]=kind
 except Exception as error:errors[key]=str(error)
output=Path('/tmp')/(binary.parent.name+'-'+binary.name+'-static-snapshot-v3.json')
output.write_text(json.dumps(dict(binary=str(binary),binary_sha256=hashlib.sha256(b).hexdigest(),breakpoint='main before configuration',status='PASS_CAPTURE' if not errors else 'ERROR',hashes=result,kinds=kinds,errors=errors),indent=2))
print('SNAPSHOT',output,len(result),'errors',len(errors))
