from setup import *
s=go('cat','native_harness.cpp').decode()
old='const bool supported = (build.at("profile")'
assert s.count(old)==1
s=s.replace(old,"""const int third=build.at("classes").at(2).get<int>();
                const int dd=input.at("encounter").value("nuke_spell",0);
                const bool diagnostic_cast = policy=="caster_heal" && build.at("classes")==json::array({1,2,third}) &&
                        build.at("profile")=="war-clr-"+std::to_string(third) && (third==6 || (third>=10 && third<=14)) &&
                        (dd==0 || (dd>0 && dd<2000 && c->GetSpellMinLevel(dd)<=60 && spells[dd].classes[third-1]<=60));
                const bool supported = diagnostic_cast || (build.at("profile")""")
put(b,t+'/deep_harness.cpp',s.encode())
s=go('cat','linkraid.py').decode().replace('native_harness.o','deep_harness.o').replace('raidprobe','deepcast').replace('args=shlex',"""args=[v.replace("native_harness.cpp","deep_harness.cpp").replace("native_harness.o","deep_harness.o") for v in u.flags("native_harness")]
assert any("deep_harness.cpp" in v for v in args)
sp.run(args,cwd=u.BUILD,check=True)
args=shlex""")
put(b,t+'/deepbuild.py',s.encode())
print(go('sh','-c','python3 deepbuild.py >deepbuild.log 2>&1 && python3 casters.py cast2 deepcast >cast2.log 2>&1;head -4 deepbuild.log;head -5 cast2.log;tail -3 cast2.log').decode())
