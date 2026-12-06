"""Optional offline debug stripping with explicit ELF/load-image provenance."""
import base64
import hashlib
import json
from pathlib import Path
import re
import struct
import subprocess

HERE=Path(__file__).resolve().parent
ROOT=(HERE/'../../../..').resolve()
CONTAINER='nightcap-qa-build-20261127'
STAGE='/tmp/nightcap-item-stat-rounding-scope-stripped-20261206-v1'
ORIGINAL='/tmp/nightcap-item-stat-rounding-scope-20261206-v3/production/after/zone'
PIN='bd6cd9c11b9bf0d25d04176d6b43f993f69d8acf2ed3e1513197a764f8f42589'

def digest(raw):return hashlib.sha256(raw).hexdigest()
def sha(path):return digest(path.read_bytes())
def write(path,value):path.write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')

def elf(raw):
    assert raw[:6]==b'\x7fELF\x02\x01','Expected ELF64 little-endian'
    phoff,shoff=struct.unpack_from('<QQ',raw,32)
    phsize,phnum,shsize,shnum,strings=struct.unpack_from('<HHHHH',raw,54)
    assert phsize==56 and shsize==64
    ph=[struct.unpack_from('<IIQQQQQQ',raw,phoff+i*phsize) for i in range(phnum)]
    sh=[struct.unpack_from('<IIQQQQIIQQ',raw,shoff+i*shsize) for i in range(shnum)]
    tab=raw[sh[strings][4]:sh[strings][4]+sh[strings][5]]
    names=lambda row:tab[row[0]:].split(b'\0',1)[0].decode()
    return ph,{names(row):row for row in sh}

def compare(before,after):
    bp,bs=elf(before);ap,ass=elf(after)
    assert bp==ap,'Program headers changed'
    allocated={n:r for n,r in bs.items() if r[2]&2}
    assert set(allocated)=={n for n,r in ass.items() if r[2]&2},'Allocated section set changed'
    for name,row in allocated.items():
        other=ass[name]
        assert row[1:6]==other[1:6], 'Allocated section metadata changed: '+name
        if row[1]!=8:
            assert before[row[4]:row[4]+row[5]]==after[other[4]:other[4]+other[5]],'Allocated bytes changed: '+name
    # Section-table location/count fields are ELF metadata within the first load
    # segment. They must change after debug removal; no other mapped byte may.
    metadata=set(range(40,48))|set(range(60,64))
    segments=[];changes=[]
    for row in bp:
        if row[0]!=1:continue
        offset,size=row[2],row[5]
        left=bytearray(before[offset:offset+size]);right=bytearray(after[offset:offset+size])
        assert len(left)==len(right)==size
        for i,(a,b) in enumerate(zip(left,right)):
            if a!=b:
                assert offset+i in metadata,'Non-metadata PT_LOAD byte changed'
                changes.append(offset+i)
        for absolute in metadata:
            if offset<=absolute<offset+size:left[absolute-offset]=right[absolute-offset]=0
        assert left==right
        segments.append(dict(offset=offset,size=size,flags=row[1],normalized_sha256=digest(left)))
    removed=sorted(set(bs)-set(ass))
    assert removed and all(n.startswith('.debug') for n in removed),removed
    return dict(program_headers_unchanged=True,allocated_sections_unchanged=len(allocated),
                load_segments=segments,changed_load_header_metadata_offsets=changes,
                removed_sections=removed,note='Only ELF section-table locator/count fields differ inside mapped bytes; all compiled allocated sections and executable segment bytes are identical.')

def native():
    source=Path(ORIGINAL);assert sha(source)==PIN
    folder=Path(STAGE);assert not folder.exists(),'Fresh output required';folder.mkdir()
    candidate=folder/'zone'
    subprocess.run(['objcopy','--strip-debug',str(source),str(candidate)],check=True)
    original=source.read_bytes();stripped=candidate.read_bytes()
    proof=compare(original,stripped)
    # Prove the verifier rejects an executable/allocated byte mutation.
    _,sections=elf(stripped);position=sections['.text'][4];bad=bytearray(stripped);bad[position]^=1
    try:compare(original,bad)
    except AssertionError:pass
    else:raise AssertionError('Mutation rejection failed')
    symbols=[];dependencies=[]
    for path in (source,candidate):
        symbols.append(subprocess.check_output(['readelf','--dyn-syms','--wide',str(path)]))
        result=subprocess.run(['ldd','-r',str(path)],text=True,capture_output=True,check=True)
        output=result.stdout+result.stderr
        assert 'not found' not in output and 'undefined symbol' not in output
        dependencies.append(re.sub(r'0x[0-9a-fA-F]+','0xADDR',output))
    assert symbols[0]==symbols[1] and dependencies[0]==dependencies[1]
    empty=folder/'empty';empty.mkdir()
    run=subprocess.run([str(candidate)],cwd=empty,text=True,capture_output=True,timeout=45)
    output=run.stdout+run.stderr
    assert run.returncode==1 and 'Loading server configuration failed' in output and 'Connecting to MySQL' not in output
    (folder/'startup.log').write_text(output)
    proof.update(status='PASS',input_zone_sha256=PIN,zone_sha256=sha(candidate),input_bytes=len(original),output_bytes=len(stripped),
                 command=['objcopy','--strip-debug'],dynamic_symbols_unchanged=True,dependencies_unchanged=True,
                 allocated_mutation_rejected=True,missing_config_smoke='PASS before database connection',
                 objcopy_version=subprocess.check_output(['objcopy','--version'],text=True).splitlines()[0])
    write(folder/'strip-proof.json',proof)
    print(json.dumps(dict(status='PASS',bytes=len(stripped),sha256=sha(candidate))))

def main():
    source=Path(__file__).read_bytes();pin=digest(source)
    code="import base64;ns={'__name__':'strip_worker','__file__':'/tmp/strip_successor.py'};exec(compile(base64.b64decode("+repr(base64.b64encode(source).decode())+"),ns['__file__'],'exec'),ns);ns['native']()"
    subprocess.run(['docker','exec',CONTAINER,'python3','-B','-c',code],check=True)
    assert digest(Path(__file__).read_bytes())==pin
    out=ROOT/'artifacts/item-stat-rounding-scope-20261206/native/production-successor-stripped-v1'
    assert not out.exists();out.mkdir(parents=True)
    subprocess.run(['docker','cp',CONTAINER+':'+STAGE+'/.',str(out)],check=True)
    proof=json.loads((out/'strip-proof.json').read_text());assert sha(out/'zone')==proof['zone_sha256']
    before=ROOT/'artifacts/item-stat-rounding-scope-20261206/native/production-successor-v1'
    full=json.loads((before/'build.json').read_text());assert full['candidate']==PIN and full['status']=='PASS'
    proof.update(source_sha256=pin,original_native_receipt_sha256=sha(before/'build.json'),
                 original_operator_receipt_sha256=sha(before/'operator-build.json'),original_layout_receipt_sha256=sha(before/'item-layout-receipt.json'))
    write(out/'strip-proof.json',proof)
    for name in ['build.json','operator-build.json','item-layout-receipt.json']:
        (out/('original-'+name)).write_bytes((before/name).read_bytes())
    typed=json.loads((before/'item-layout-receipt.json').read_text())
    typed.update(candidate_zone_sha256=proof['zone_sha256'],unstripped_candidate_zone_sha256=PIN,
                 post_link_strip_proof_sha256=sha(out/'strip-proof.json'),original_layout_receipt_sha256=sha(before/'item-layout-receipt.json'),
                 scope='Original compiled layout plus authenticated post-link debug stripping; no allocated section or ItemData layout changes')
    write(out/'item-layout-receipt.json',typed)
    operator=json.loads((before/'operator-build.json').read_text())
    operator.update(candidate=proof['zone_sha256'],binaries={'zone':proof['zone_sha256']},unstripped_candidate_zone_sha256=PIN,
                    post_link_strip_proof_sha256=sha(out/'strip-proof.json'),layout_receipt_sha256=sha(out/'item-layout-receipt.json'),
                    artifact_directory=str(out),scope='Compiled correction plus verified debug-only postprocessing; original full native receipt retained separately')
    write(out/'operator-build.json',operator)
    write(HERE/'stripped-successor-audit.json',dict(status='PASS',input_zone_sha256=PIN,zone_sha256=proof['zone_sha256'],
          input_bytes=proof['input_bytes'],output_bytes=proof['output_bytes'],strip_proof_sha256=sha(out/'strip-proof.json'),
          operator_receipt_sha256=sha(out/'operator-build.json'),layout_receipt_sha256=sha(out/'item-layout-receipt.json'),
          source_sha256=pin,artifact_directory=str(out),note=proof['note'],live=False))
    print(json.dumps(dict(status='PASS',artifact_directory=str(out),sha256=proof['zone_sha256'],bytes=proof['output_bytes'])))

if __name__=='__main__':main()
