-- Run from repository root with Lua 5.1.
local cases = {
 {"airplane/#Master_of_Elements", 28034, 28032,28009,28006,28033},
 {"burningwood/Faelin_Bloodbriar",20487,20481},
 {"burningwood/a_sarnak_imitator",10650,10639},
 {"citymist/#Marl_Kastane",14383,14384},
 {"emeraldjungle/Spirit_Sentinel_",10651,1674},
 {"highpass/Stanos_Herkanor",11057,28013,7506,7505},
 {"highpasshold/Stanos_Herkanor",11057,28013,7506,7505},
 {"northkarana/Xanuusus",20488,20483,20484},
 {"northkarana/Xanuusus",20490,20699,20697,20698,20440},
 {"fearplane/Irak_Altil",10099,29010,11050},
}
local function noop() end
local function stub(t) return setmetatable(t,{__index=function() return noop end}) end
eq=stub({say_link=function(s) return s end,get_qglobals=function() return {} end})
package.loaded.items={
 check_turn_in=function(trade,items)
  for _,id in pairs(items) do if not trade[id] then return false end end
  for _,id in pairs(items) do trade[id]=nil end
  return true
 end,
 return_items=function(_,c,t) c.remaining=t end
}
for _,row in ipairs(cases) do
 for _,mode in ipairs({"eligible","locked","partial"}) do
  local file,id=row[1],row[2]
  local earned,scroll,paladin=0,0,0
  local c=stub({
   CanReceiveEpic=function(_,n) return mode~="locked" and n==id end,
   GrantEpic=function(_,n) assert(n==id);earned=earned+1 end,
   RecordEpic=function(_,n) assert(n==10099);earned=earned+1 end,
   SummonItem=function(_,n)
    if n==19436 then scroll=scroll+1 elseif n==810099 then paladin=paladin+1 else error(n) end
   end,
   GetModCharacterFactionLevel=function() return 100 end,
   GetFaction=function() return 1 end,
   GetName=function() return "Tester" end,
   GetCleanName=function() return "Tester" end,
   Class=function() return "Warrior" end
  })
  local t={}
  for i=3,#row do t[row[i]]=true end
  if mode=="partial" then t[row[#row]]=nil end
  event_trade=nil
  dofile('server-mods/quests/'..file..'.lua')
  event_trade({other=c,self=stub({}),trade=t})
  local expected=mode=="eligible" or (id==10099 and mode=="locked")
  assert(earned==(expected and 1 or 0),file..mode)
  assert(scroll==((expected and id==28034) and 1 or 0))
  assert(paladin==((expected and id==10099) and 1 or 0))
  if expected then assert(not next(t),file) elseif mode=="locked" then assert(t[row[3]],file) end
 end
end
print("30 Lua final hand-ins passed")
