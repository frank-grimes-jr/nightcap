-- Run with Lua 5.1 from the checkout root.
function string:findi(needle)
	return self:lower():find(needle:lower(), 1, true)
end

local function script(path)
	local env = setmetatable({}, {__index = _G})
	setfenv(assert(loadfile("server-mods/quests/" .. path .. ".lua")), env)()
	return assert(env.event_say)
end

local kirak = script("nektulos/Kirak_Vil")
local function say(callback, slots, message, engaged)
	local client, npc = {}, {}
	local out = {items = 0, speech = 0, attacks = 0, emotes = 0}
	function client:CanEarnEpic(id)
		assert(id == 3)
		return slots[1] == id or slots[2] == id or slots[3] == id
	end
	function client:SummonItem(id)
		assert(id == 29008)
		out.items = out.items + 1
	end
	function npc:IsEngaged() return engaged end
	function npc:Say(text) out.speech = out.speech + 1 end
	function npc:Emote(text) out.emotes = out.emotes + 1 end
	function npc:AddToHateList(who, hate)
		assert(who == client and hate > 0)
		out.attacks = out.attacks + 1
	end
	callback({other = client, self = npc, message = message})
	return out
end

for _, slots in ipairs({{3}, {1,3}, {1,2,3}, {1,2,4}}) do
	local expected = slots[3] == 4 and 0 or 1
	assert(say(kirak, slots, "i am a paladin").attacks == expected)
	assert(say(kirak, slots, "  I AM  A Paladin! ").attacks == expected)
	assert(say(kirak, slots, "I am a paladin", true).attacks == 0)
	for _, text in ipairs({"Hail", "I am a paladin trainer", "Not I am a paladin", "paladin"}) do
		assert(say(kirak, slots, text).attacks == 0)
	end
	for _, zone in ipairs({"freportw", "freeporteast"}) do
		local woman = script(zone .. "/peasant_woman")
		assert(say(woman, slots, "Hail").emotes == 1)
		assert(say(woman, slots, "water").speech == expected)
		assert(say(woman, slots, "water").items == 0)
		assert(say(woman, slots, "I will take it to him").items == expected)
		assert(say(woman, slots, "goodbye").items == 0)
	end
end
print("PASS: Kirak and both water routes, three Paladin slots and negative controls")
