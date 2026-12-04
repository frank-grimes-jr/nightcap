"""Pure fault tests for the release's full-row and cache guards."""
import copy,json,struct,tempfile,unittest
from pathlib import Path
from content import Policy,cache_check,row_hash

class ContentTests(unittest.TestCase):
    def setUp(self):
        self.folder=Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.layout={'size':40,'ID':0,'HP':4,'Mana':8,'HealAmt':12,'SpellDmg':16,'HeroicStr':20}
        before={'id':1,'Name':'Test','hp':1,'mana':2,'healamt':3,'spelldmg':4,'heroic_str':1,'damage':7}
        after=dict(before,hp=5,mana=5,healamt=5,spelldmg=5,heroic_str=5)
        self.data={'policy':{'1':{f:after[f] for f in before if before[f]!=after[f]}},'before':{'1':before},'after':{'1':after}}
        path=self.folder/'policy.json';path.write_text(json.dumps(self.data));self.policy=Policy(path)
        self.old=self.folder/'old';self.new=self.folder/'new'
        self.old.write_bytes(self.cache(False));self.new.write_bytes(self.cache(True))

    def cache(self,after):
        slots=3;capacity=used=2;size=self.layout['size']
        buf=bytearray(20+slots*4+size*capacity)
        struct.pack_into('<IIII',buf,0,len(buf)-8,slots,capacity,used)
        struct.pack_into('<III',buf,16,0xffffffff,0,1)
        for index,ident in enumerate((1,2)):
            pos=16+slots*4+size*index;struct.pack_into('<I',buf,pos,ident)
            for field in ('hp','mana','healamt','spelldmg','heroic_str'):
                native={'hp':'HP','mana':'Mana','healamt':'HealAmt','spelldmg':'SpellDmg','heroic_str':'HeroicStr'}[field]
                value=self.data['after' if after else 'before']['1'][field] if ident==1 else 17
                struct.pack_into('<i',buf,pos+self.layout[native],value)
        return buf

    def test_all_allowed_offsets_and_reverse(self):
        result=cache_check(self.old,self.new,self.layout,self.policy)
        self.assertEqual((result['records'],result['changed'],result['unchanged']),(2,1,1))
        cache_check(self.new,self.old,self.layout,self.policy,reverse=True)

    def test_unrelated_byte_and_row_fail(self):
        for index,offset in ((0,30),(1,4)):
            buf=self.cache(True);buf[28+index*40+offset]^=1;self.new.write_bytes(buf)
            with self.assertRaises(AssertionError):cache_check(self.old,self.new,self.layout,self.policy)

    def test_wrong_allowed_target_and_old_preimage_fail(self):
        for target in (self.old,self.new):
            original=target.read_bytes();buf=bytearray(original);buf[32]^=1;target.write_bytes(buf)
            with self.assertRaises(AssertionError):cache_check(self.old,self.new,self.layout,self.policy)
            target.write_bytes(original)

    def test_missing_identity_and_header_drift_fail(self):
        for offset in (12,28):
            buf=self.cache(True);struct.pack_into('<I',buf,offset,0);self.new.write_bytes(buf)
            with self.assertRaises(AssertionError):cache_check(self.old,self.new,self.layout,self.policy)

    def test_full_row_hash_verifies_protected_fields(self):
        a=self.data['before']['1'];pin=row_hash(a,self.policy.columns)
        self.assertEqual(self.policy.verify(lambda q,db:f'1\t{pin}','before'),1)
        changed=dict(a,damage=8);bad=row_hash(changed,self.policy.columns)
        with self.assertRaises(AssertionError):self.policy.verify(lambda q,db:f'1\t{bad}','before')
        with self.assertRaises(AssertionError):self.policy.verify(lambda q,db:'','before')

    def test_policy_rejects_unowned_or_reduced_fields(self):
        for field,value in [('damage',10),('hp',0)]:
            d=copy.deepcopy(self.data);d['after']['1'][field]=value;d['policy']['1'][field]=value
            p=self.folder/'bad.json';p.write_text(json.dumps(d))
            with self.assertRaises(AssertionError):Policy(p)

if __name__=='__main__':unittest.main()
