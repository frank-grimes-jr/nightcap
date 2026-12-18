-- Fiery Defender. Start normal combat with the speaker, once per engagement.
function event_say(e)
	if e.self:IsEngaged() or not e.message:lower():match("^%s*i%s+am%s+a%s+paladin[.!?]*%s*$") then
		return
	end
	if e.other:CanEarnEpic(3) then
		e.self:Say("Then draw your blade, paladin!")
		e.self:AddToHateList(e.other, 1)
	end
end
