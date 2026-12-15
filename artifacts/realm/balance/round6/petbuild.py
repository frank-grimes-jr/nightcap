from setup import *
o=a/'round6'
s=go('cat','skills6_c.cpp').decode().replace('id!=1676 && id!=1574','id!=1676 && id!=1574 && id!=1678 && id!=2631')
put(b,t+'/pets6_c.cpp',s.encode())
s=go('cat','earn_h.cpp').decode().replace('CalcBonuses();\n\t\treturn purchases;', '''for(auto rid:{537,1213,1611,4688,5136,538,1218,1615,4692,5140}){
 auto *rank=zone->GetAlternateAdvancementRank(rid);
 if(rank)std::cerr<<"QA6 "<<rid<<" usable "<<CanUseAlternateAdvancementRank(rank)<<" have "<<GetAA(rid)<<" buy "<<CanPurchaseAlternateAdvancementRank(rank,true,true)<<std::endl;
 }
 CalcBonuses();
 return purchases;''')
assert 'QA6 ' in s
put(b,t+'/pets6_h.cpp',s.encode())
s=go('cat','earnlink.py').decode().replace('earn_c','pets6_c').replace('earn_h','pets6_h').replace('earnprobe','pets6probe')
put(b,t+'/pets6link.py',s.encode())
print(go('sh','-c','python3 pets6link.py >pets6link.log 2>&1;grep "error:" pets6*.err|head;tail -1 pets6link.log|cut -c1-120').decode())
