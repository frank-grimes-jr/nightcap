-- Run from the repo root with Lua 5.1. Exercise the actual global quest events.
package.preload.dragons_of_norrath = function()
    return {fix_invalid_faction_state = function() end}
end
Class = setmetatable({}, {__index = function(_, key) return key end})
MT = {Yellow = 1}
bit = {band = function(mask, flag) return math.floor(mask / flag) % 2 * flag end}
dofile("server-mods/quests/global/global_player.lua")
local level, classes, age, don, omens, flags = 49, {1,0,13}, 0, false, false, nil
local paths = {0,0,0}
local owned, granted = {[2220]=1}, {}
eq = {
    is_dragons_of_norrath_enabled = function() return don end,
    is_omens_of_war_enabled = function() return omens end,
    get_qglobals = function() return {mpg_group_trials=flags} end,
}
local player = {
    GetLevel = function() return level end,
    GetClass = function() return classes[1] end,
    IsSingleClassWorld = function() return paths[2] > 0 end,
    GetAAPath = function(_, slot) return paths[slot] end,
    GetClass2 = function() return classes[2] end,
    GetClass3 = function() return classes[3] end,
    GetAccountAge = function() return age end,
    GetAAByAAID = function(_, id) return owned[id] or 0 end,
    GrantAlternateAdvancementAbility = function(_, id, points)
        assert(points > (owned[id] or 0))
        granted[id] = (granted[id] or 0) + 1
        owned[id] = points
        return true
    end,
    Message = function() end,
}
local e = {self=player}
event_connect(e)
assert(owned[17785]==1 and owned[16001]==nil and owned[481]==nil)
level = 50
event_level_up(e)
assert(owned[16001]==1)
event_connect(e)
assert(granted[17785]==1 and granted[16001]==1)
owned[16001]=nil
classes={1,2,3}
local year = 365*24*60*60
age = 14*year
flags = "35"
event_connect(e)
assert(owned[466]==nil and owned[481]==nil and owned[16001]==nil)
omens, don, age = true, true, year-1
event_connect(e)
assert(owned[466]==3 and owned[481]==nil and owned[471]==nil)
age = 2*year
event_connect(e)
assert(owned[481]==1 and owned[482]==1 and owned[483]==nil and granted[466]==1)
flags = "63"
age = 14*year
event_connect(e)
assert(owned[600]==1 and owned[466]==6 and granted[466]==2)
flags = "127"
owned[466]=nil
event_connect(e)
assert(owned[466]==nil and owned[488]==nil)
classes={1,0,0}
paths={0,2,13}
event_connect(e)
assert(owned[16001]==nil and granted[16001]==1 and player:GetClass3()==0)
