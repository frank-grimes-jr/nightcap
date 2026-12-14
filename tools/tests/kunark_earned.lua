local root = arg[1]
local awards = {}
local trade = {}
package.preload.items = function()
    return {
        check_turn_in = function(items, needs)
            return items[1] == needs.item1 and items[2] == needs.item2
        end,
        return_items = function() end
    }
end
eq = {depop=function() end}
local e = {
    self={Say=function() end, Emote=function() end},
    other={GetCleanName=function() return "QA" end,
        QuestReward=function(_,npc,c,s,g,p,id) table.insert(awards,id) end}
}
dofile(root.."/charasis/the_spirit_of_Rile.lua")
e.trade={30995}
event_trade(e)
assert(#awards==0)
e.trade={30995,5148}
event_trade(e)
assert(#awards==1 and awards[1]==605149)
print('Rile incomplete and complete passed')
