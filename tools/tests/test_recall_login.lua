-- Run from the repository root with Lua 5.1.
package.preload.dragons_of_norrath = function()
    return { fix_invalid_faction_state = function() end }
end
Class = setmetatable({}, { __index = function(_, key) return key end })
dofile("server-mods/quests/global/global_player.lua")
grant_veteran_aa = function() end
MT = { Yellow = 1 }

local function login(owned, first_login, old_marker)
    local messages = 0
    eq = {
        is_omens_of_war_enabled = function() return false end,
        get_qglobals = function() return {pok_attuned = old_marker and "1" or nil} end
    }
    local client = {
        GetAAByAAID = function(_, family)
            if family == 17785 then return 1 end
            assert(family == 2220)
            return owned
        end,
        GrantAlternateAdvancementAbility = function() error("unexpected late grant") end,
        Message = function(_, _, message)
            if message:find("Nightcap Recall", 1, true) then
                assert(message:find("General") and message:find("Hotkey"))
                messages = messages + 1
            end
        end,
        GetClass = function() return 17 end,
        GetLevel = function() return 1 end,
        GetClass2 = function() return 0 end,
        GetClass3 = function() return 0 end
    }
    event_connect({ self = client, is_first_login = first_login })
    return messages
end

for _, marker in ipairs({false, true}) do
    assert(login(1, true, marker) == 1)
    assert(login(1, false, marker) == 0)
    assert(login(0, true, marker) == 0)
    assert(login(0, false, marker) == 0)
end
