// Controlled landing diagnostic: captured NPC, actual AA cast and Damage path,
// no NPC Process/AI or terrain. Separate from the raid-pressure encounter matrix.
json NightcapBalanceBlazeProbe(Client *c, const json &input)
{
	if (!virtual_clock || !input.value("offensive_probe",false) || input.at("rank_id") != 4917) {
		throw std::runtime_error("Unsupported controlled Blaze probe");
	}
	auto *rank = ValidateActiveRank(c,4917);
	const auto *type = content_db.LoadNPCTypesData(32040);
	if (!type || !c->IsMulticlassMember(12)) { throw std::runtime_error("Blaze fixture requires captured Nagafen and Wizard"); }
	auto *npc = new BalanceNPC(type,nullptr,glm::vec4(0,0,0,0),GravityBehavior::Water);
	npc->capture_damage = true;
	c->SetName("BalanceBlaze"); c->ChangeSize(6,true); c->SetPosition(10,0,0);
	c->SetHP(c->GetMaxHP()); c->Mob::SetMana(c->GetMaxMana());
	entity_list.AddClient(c); entity_list.AddNPC(npc,false); c->SetTarget(npc);
	is_zone_loaded = true;
	streams.at(c)->capture_messages = true;
	json trace=json::array(),actions=json::array();
	auto sample=[&]() { auto state=AABuffState(c);state["ms"]=Timer::GetCurrentTime();state["max_mana"]=c->GetMaxMana();state["npc_hp"]=npc->GetHP();trace.push_back(state); };
	sample();
	for(int ms=50;ms<=10000;ms+=50) {
		Advance(50);
		if(!c->Process()) throw std::runtime_error("Controlled caster stopped");
		if(ms==50) actions.push_back(AttemptAA(c,rank));
		sample();
	}
	return {{"actions",actions},{"trace",trace},{"damage_ledger",npc->damage_ledger},{"events",streams.at(c)->events},
		{"scope","Actual purchased rank3 AA cast, resource and native Damage path on captured Nagafen; NPC AI/processing and terrain omitted to isolate an uninterrupted landing. Not encounter balance evidence."}};
}

