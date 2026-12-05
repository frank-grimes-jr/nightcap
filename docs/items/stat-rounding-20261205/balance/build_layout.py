"""Pin typed layout to current production VFS and compare reused combat objects."""
import argparse,gzip,hashlib,importlib.util,json,mmap,struct,subprocess
from pathlib import Path
R=Path('/tmp/nightcap-balance-classic-20261204');HERE=R/'rounding-20261205'
CURRENT=Path('/tmp/item-attunement-all-final-20261204')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--local',action='store_true');args=ap.parse_args()
    suffix='-local' if args.local else ''
    current_root=R/'combined-local' if args.local else CURRENT
    vfs=current_root/'after/vfs.json';layer=json.loads(vfs.read_bytes());roots={r['name']:r for r in layer['roots']}
    spec=importlib.util.spec_from_file_location('shipping_builder','/work/build.py');b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
    source=b.source/'common/item_data.h';header=Path(roots.get(str(source),{}).get('external-contents',str(source)))
    cmd=b.flags(b.obj_path/'main.cpp.o');cmd=cmd[:cmd.index('-MD')]
    index=cmd.index('-include-pch');assert cmd[index-1]=='-Xclang';del cmd[index-1:index+3]
    # Remove forced zone-PCH inclusion as well: this standalone layout program
    # does not link the zone's RuleManager global initialization. Definitions,
    # target flags, include roots and the actual ItemData header remain exact.
    index=cmd.index('-include');assert cmd[index-1]=='-Xclang' and cmd[index+1]=='-Xclang';del cmd[index-1:index+3]
    binary=HERE/('item_layout'+suffix)
    cmd += ['-ivfsoverlay',str(vfs),'-I'+str(b.source),str(HERE/'item_layout.cpp'),'-o',str(binary)]
    subprocess.run(cmd,check=True)
    result=json.loads(subprocess.check_output([str(binary)]))
    assert len(result['fields'])==24 and all(r['signed'] for r in result['fields'].values())
    assert result['size']==1332 and result['ID']==440,'Unexpected shipping ABI drift'
    layout_file=HERE/('item-layout'+suffix+'.json');layout_file.write_text(json.dumps(result,indent=2)+'\n')
    receipt=dict(source_sha256=sha(HERE/'item_layout.cpp'),header_path=str(header),header_sha256=sha(header),vfs_sha256=sha(vfs),
                 binary_sha256=sha(binary),layout_sha256=sha(layout_file),shared_memory_sha256=sha(R/'shared_memory'),command=cmd,
                 paired_zone_sha256=sha(current_root/'after/zone'),source_root=str(b.source),
                 initial_layout_withdrawn='Initial /home/eqemu/code base-header probe was not shipping; replaced with exact retained compile root and flags')
    with (R/'shared/items').open('rb') as f,mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ) as cache:
        payload,slots,capacity,used=struct.unpack_from('<IIII',cache)
        assert len(cache)==payload+8==20+slots*4+result['size']*capacity
        inputs=json.loads((HERE/'input.json').read_bytes());checked=0
        for ident,vector in inputs['vectors'].items():
            ident=int(ident);index=struct.unpack_from('<I',cache,16+ident*4)[0];assert index<used
            offset=16+slots*4+result['size']*index
            assert struct.unpack_from('<I',cache,offset+result['ID'])[0]==ident
            for name,value in vector['before'].items():
                field=result['fields'][name];actual=struct.unpack_from('<'+field['format'],cache,offset+field['offset'])[0]
                if field['format']=='b':value=(value+128)%256-128
                assert actual==value,(name,actual,value)
            checked+=1
        receipt['fixture_cache_verification']=dict(size=len(cache),slots=slots,capacity=capacity,used=used,checked_item_ids_and_fields=checked)
    # Retained whole-link comparison documents exactly which units changed since
    # the tested Classic shipping combat binary; never silently call it identical.
    current=json.loads(gzip.decompress((CURRENT/'native-build.json.gz').read_bytes()))
    previous=json.loads((R/'combined-build-results.json').read_bytes())['candidate_link_inputs']
    def named(inputs):return {Path(p).name:(p,h) for p,h in inputs.items()}
    left,right=named(previous),named(current['link_inputs'])
    receipt['changed_link_inputs']=[dict(name=n,previous=left.get(n),current=right.get(n)) for n in sorted(left.keys()|right.keys()) if left.get(n,('',None))[1]!=right.get(n,('',None))[1]]
    (HERE/('item-layout-receipt'+suffix+'.json')).write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(dict(size=result['size'],ID=result['ID'],fields=len(result['fields']),header_sha256=receipt['header_sha256'],changed_link_names=[r['name'] for r in receipt['changed_link_inputs']])))
if __name__=='__main__':main()
