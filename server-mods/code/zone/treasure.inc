// Compiled with client_living_economy.cpp. All map state is per character.
// A guardian is transient. Only the owner's map and paid, immutable rolls persist.
namespace NightcapTreasure {
namespace {
uint64 Now()
{
	return std::chrono::duration_cast<std::chrono::seconds>(
		std::chrono::steady_clock::now().time_since_epoch()).count();
}

struct MapRecord {
	std::string id;
	unsigned tier = 0, site = 0;
	bool won = false;
	uint32 items[3] = {};
	std::string drops[3];
};

bool Prize(unsigned tier, uint32 id)
{
	const auto item = database.GetItem(id);
	if (!item || item->ID != id) { return false; }
	if (NightcapOrnaments::Design(*item)) { return true; }
	if (!ValidPrize(tier,id)) { return false; }
	if (id < 186400) { return item->Slots && !item->MaxCharges && item->NoRent; }
	return item->ItemType == 54 && item->AugType == 64 && item->ReqLevel == (tier ? Tiers[tier].level : 15);
}

bool ValidMap(const MapRecord &m)
{
	if (!Valid(m.tier,m.site) || !NightcapLoot::ValidDropID(m.id) || !Prize(m.tier,m.items[0])) { return false; }
	const auto &gems = Materials[m.tier];
	if (std::find(gems,gems+4,m.items[1]) == gems+4 || (m.items[2] && m.items[2] != Essence)) { return false; }
	for (int i=0; i<3; ++i) {
		if (!NightcapLoot::ValidDropID(m.drops[i]) || (m.items[i] && !database.GetItem(m.items[i]))) { return false; }
		for (int j=0; j<i; ++j) { if (m.drops[i]==m.drops[j]) { return false; } }
	}
	return true;
}

MapRecord Read(uint32 character)
{
	auto rows = database.QueryDatabase(fmt::format(
		"SELECT map_id,tier,site,defeated_at IS NOT NULL,prize,material,essence,prize_id,material_id,essence_id "
		"FROM nightcap_treasure_maps WHERE active_owner={} AND character_id={}",character,character),false);
	if (!rows.Success() || rows.RowCount()>1) { throw std::runtime_error("map lookup"); }
	MapRecord m;
	if (!rows.RowCount()) { return m; }
	auto r = rows.begin();
	m.id = r[0];
	m.tier = Strings::ToUnsignedInt(r[1]);
	m.site = Strings::ToUnsignedInt(r[2]);
	m.won = Strings::ToUnsignedInt(r[3])==1;
	m.items[0] = Strings::ToUnsignedInt(r[4]);
	m.items[1] = Strings::ToUnsignedInt(r[5]);
	m.items[2] = Strings::ToUnsignedInt(r[6]) ? Essence : 0;
	for (int i=0; i<3; ++i) { m.drops[i]=r[7+i]; }
	if (!ValidMap(m)) { throw std::runtime_error("map catalogue drift"); }
	return m;
}

MapRecord Roll(unsigned tier)
{
	MapRecord m;
	m.id = NightcapLoot::NewDropID();
	m.tier = tier;
	m.site = tier * SitesPerTier + zone->random.Int(0,SitesPerTier-1);
	const unsigned prize = zone->random.Int(0,99);
	if (prize<40) {
		m.items[0] = Equipment[tier][zone->random.Int(0,5)];
	} else if (prize<80) {
		m.items[0] = GemBase(tier) + zone->random.Int(0,7) + 200000*Quality(tier,zone->random.Int(0,99));
	} else {
		m.items[0] = NightcapHunt::TreasureOrnament();
	}
	m.items[1] = Materials[tier][zone->random.Int(0,3)];
	m.items[2] = zone->random.Int(1,100)<=static_cast<int>(Tiers[tier].essence) ? Essence : 0;
	for (auto &id:m.drops) { id=NightcapLoot::NewDropID(); }
	if (!ValidMap(m)) { throw std::runtime_error("reward unavailable"); }
	return m;
}

bool Sales(bool lock)
{
	auto result = database.QueryDatabase(fmt::format(
		"SELECT id FROM nightcap_treasure_config WHERE id=1 AND sales=1 AND revision={}{}",
		Revision,lock ? " FOR UPDATE" : ""),false);
	return result.Success() && result.RowCount()==1;
}

// All SQL in this transaction runs without reconnect/retry. An uncertain COMMIT
// must disconnect before the current wallet can be saved over the new balance.
bool Purchase(Client *c, const MapRecord &m, uint32 platinum)
{
	const uint32 ch = c->CharacterID(), cost = Tiers[m.tier].price;
	if (platinum<cost) { return false; }
	auto ready = database.QueryDatabase(std::string(
		"SELECT @@in_transaction,(SELECT COUNT(*) FROM information_schema.TABLES WHERE TABLE_SCHEMA=DATABASE() "
		"AND TABLE_NAME IN ('nightcap_treasure_config','nightcap_treasure_maps','character_currency','character_advloot_claims',"
		"'inventory','character_evolving_items') AND ENGINE='InnoDB'),(SELECT COUNT(*) FROM information_schema.TRIGGERS "
		"WHERE TRIGGER_SCHEMA=DATABASE() AND EVENT_OBJECT_TABLE IN ('nightcap_treasure_maps','character_currency',"
		"'nightcap_treasure_config','inventory','character_advloot_claims','character_evolving_items'))"),false);
	if (!ready.Success() || ready.RowCount()!=1 || Strings::ToUnsignedInt(ready.begin()[0]) ||
		Strings::ToUnsignedInt(ready.begin()[1])!=6 || Strings::ToUnsignedInt(ready.begin()[2])) { return false; }
	const auto debit = fmt::format("UPDATE character_currency SET platinum=platinum-{} WHERE id={} AND platinum={} AND platinum>={}",
		cost,ch,platinum,cost);
	const auto save = fmt::format("INSERT INTO nightcap_treasure_maps "
		"(map_id,character_id,tier,site,cost_pp,prize,material,essence,prize_id,material_id,essence_id) "
		"VALUES ('{}',{},{},{},{},{},{},{},'{}','{}','{}')",
		m.id,ch,m.tier,m.site,cost,m.items[0],m.items[1],m.items[2]?1:0,m.drops[0],m.drops[1],m.drops[2]);
	auto one = [](const std::string &sql) {
		auto r=database.QueryDatabase(sql,false);
		return r.Success() && r.RowsAffected()==1;
	};
	auto exec = [](const std::string &sql) { return database.QueryDatabase(sql,false).Success(); };
	try {
		if (!exec("START TRANSACTION")) { return false; }
		if (Sales(true) && one(debit) && one(save)) {
			if (exec("COMMIT")) { return true; }
		} else if (exec("ROLLBACK")) { return false; }
	} catch (...) {
		// Finish below without publishing any money or replaying the transaction.
	}
	exec("ROLLBACK");
	c->QuarantineItemTransfer("Map purchase unconfirmed. Reconnect and check #treasure before buying again.");
	return false;
}

bool Public(uint32 id)
{
	return zone && zone->GetZoneID()==id && !zone->GetInstanceID() && !zone->GetInstanceVersion();
}

bool AtTessa(Client *c, uint32 id)
{
	if (!zone || !GildedCourt::Here(zone->GetZoneID(),zone->GetInstanceID(),zone->GetInstanceVersion())) { return false; }
	auto n = id ? entity_list.GetMob(id) : entity_list.GetMobByNpcTypeID(Tessa);
	return n && n->IsNPC() && n->GetNPCTypeID()==Tessa && !n->CastToNPC()->GetDepop() &&
		DistanceSquared(c->GetPosition(),n->GetPosition())<=USE_NPC_RANGE2 && c->CheckLosFN(n);
}

bool AtSite(Client *c, const Site &s, float radius)
{
	return Public(s.zone_id) && Nearby(s,c->GetX(),c->GetY(),c->GetZ(),radius);
}

bool Free(Client *c)
{
	return c->Connected() && c->ClientDataLoaded() && !c->IsZoning() && !c->IsDead() && !c->IsHoveringForRespawn() &&
		!c->IsEngaged() && !c->AutoAttackEnabled() && !c->IsCasting() && !c->IsStunned() && !c->IsMezzed() &&
		!c->IsFeared() && !c->IsAIControlled() && !(c->trade && c->trade->With()) && !c->GetTradeskillObject() &&
		!c->IsLooting() && !c->GetMerchantSessionEntityID() && c->GetInv().CursorEmpty();
}

void Chart(Client *c, const MapRecord &m, bool hint)
{
	const auto &s=Sites[m.site];
	std::string page=fmt::format("<c \"#FFD579\">{} chart &nbsp; | &nbsp; {}</c><br>{}<br><br>",
		Tiers[m.tier].name,s.zone_name,s.clue);
	if (Public(s.zone_id)) {
		const float dx=s.x-c->GetX(), dy=s.y-c->GetY();
		const float scale=std::max(4.0f,std::max(std::abs(dx),std::abs(dy))/5);
		const int col=5-static_cast<int>(std::round(dx/scale)), row=5-static_cast<int>(std::round(dy/scale));
		page+=fmt::format("North up &nbsp; | &nbsp; {:.0f} paces per square<br><table>",scale);
		for (int y=0;y<11;++y) {
			page+="<tr>";
			for (int x=0;x<11;++x) {
				page+="<td>";
				if (x==col && y==row) { page+="<c \"#FFD579\">X</c>"; }
				else if (x==5 && y==5) { page+="<c \"#82EBC7\">+</c>"; }
				else { page+="."; }
				page+="</td>";
			}
			page+="</tr>";
		}
		page+=fmt::format("</table>+ You &nbsp; | &nbsp; X Cache &nbsp; | &nbsp; {:.0f} paces<br>",std::hypot(dx,dy));
	} else {
		page+="Travel to the public zone and use #treasure to plot your position.<br>";
	}
	if (hint) { page+=fmt::format("<br>/loc {:.0f}, {:.0f}, {:.1f} (Y, X, Z)<br>",s.y,s.x,s.z); }
	page+=m.won ? "<br>The seal is broken. Use #treasure claim at the mark or beside Tessa." :
		"<br>Use #treasure dig within 16 paces of the mark. Only you and your pets can fight its guardian.";
	page+="<br><br>#treasure refreshes this chart. #treasure hint reveals the exact location.";
	if (page.size()<4096) { c->SendPopupToClient("Tessa Farcoin's treasure map",page.c_str()); }
}

void Guide(Client *c, const MapRecord &m, bool hint)
{
	const auto &s=Sites[m.site];
	Chart(c,m,hint);
	c->Message(Chat::Yellow,"%s map | %s | %s",Tiers[m.tier].name,s.zone_name,s.clue);
	if (m.won) {
		c->Message(Chat::White,"The seal is broken. Use #treasure claim at the cache or beside Tessa. Free up to three bag slots.");
	}
	if (hint) {
		c->Message(Chat::White,"Tessa's margin note reads /loc %.0f, %.0f, %.1f (Y, X, Z).",s.y,s.x,s.z);
	}
	if (!Public(s.zone_id)) {
		c->Message(Chat::White,"Travel to public %s. Use #treasure to take a bearing, or #treasure hint for the exact spot.",s.zone_name);
		return;
	}
	if (AtSite(c,s,16)) {
		c->Message(Chat::Yellow,m.won ? "The cache is at your feet. Use #treasure claim." :
			"The soil gives under your boot. Use #treasure dig and stay within 120 paces until the guardian falls.");
	} else {
		c->Message(Chat::White,"The mark is %.0f paces away. Use #treasure to refresh the chart or #treasure hint for the exact spot.",
			std::hypot(s.x-c->GetX(),s.y-c->GetY()));
	}
}

void Claim(Client *c, const MapRecord &m)
{
	if (!m.won || !(AtSite(c,Sites[m.site],16) || AtTessa(c,0))) { Guide(c,m,true); return; }
	for (int i=0; i<3; ++i) {
		const auto id=m.items[i];
		if (!id) { continue; }
		const auto &receipt=m.drops[i];
		auto prior=database.QueryDatabase(fmt::format(
			"SELECT character_id,item_id FROM character_advloot_claims WHERE drop_id='{}'",receipt),false);
		if (!prior.Success() || prior.RowCount()>1) { throw std::runtime_error("receipt lookup"); }
		if (prior.RowCount()) {
			if (Strings::ToUnsignedInt(prior.begin()[0])!=c->CharacterID() || Strings::ToUnsignedInt(prior.begin()[1])!=id) {
				throw std::runtime_error("receipt mismatch");
			}
			continue;
		}
		std::unique_ptr<EQ::ItemInstance> item(database.CreateItem(id,1));
		if (!item || c->CheckLoreConflict(item->GetItem())) {
			c->Message(Chat::Yellow,"Resolve the item conflict and use #treasure claim again. Your remaining finds are saved.");
			return;
		}
		const auto status=NightcapLoot::ReceiveItem(c,*item,{receipt});
		if (status==NightcapLoot::TransferResult::Uncertain) { return; }
		if (status!=NightcapLoot::TransferResult::Delivered) {
			c->Message(Chat::Yellow,"Make space and use #treasure claim again. Your remaining finds are saved.");
			return;
		}
		c->Message(Chat::Yellow,"You uncover %s.",item->GetItem()->Name);
	}
	auto done=database.QueryDatabase(fmt::format(
		"UPDATE nightcap_treasure_maps SET claimed_at=NOW() WHERE map_id='{}' AND active_owner={} AND defeated_at IS NOT NULL",
		m.id,c->CharacterID()),false);
	if (!done.Success() || done.RowsAffected()!=1) { throw std::runtime_error("closing treasure map"); }
	c->Message(Chat::Yellow,"Every find is accounted for. Tessa has more maps in the Gilded Court.");
}

Client *Owner(Mob *mob)
{
	if (!mob) { return nullptr; }
	if (mob->IsNPC() && mob->CastToNPC()->GetSwarmOwner()) {
		mob=entity_list.GetMob(mob->CastToNPC()->GetSwarmOwner());
	}
	auto owner=mob ? mob->GetUltimateOwner() : nullptr;
	return owner && owner->IsClient() ? owner->CastToClient() : nullptr;
}

void Dig(Client *c, const MapRecord &m)
{
	const auto &s=Sites[m.site];
	if (m.won || !AtSite(c,s,16)) { Guide(c,m,true); return; }
	for (const auto &entry:entity_list.GetNPCList()) {
		auto n=entry.second;
		if (Guardian(n) && !n->GetDepop() && n->GetEntityVariable("treasure-map")==m.id) {
			c->Message(Chat::Yellow,"Your guardian is still here. Defeat it to break the seal.");
			return;
		}
	}
	auto def=content_db.LoadNPCTypesData(FirstGuardian+m.tier);
	glm::vec3 ground(s.x,s.y,s.z+3);
	if (!def || !zone->HasMap() || !zone->CanDoCombat() ||
		!(std::abs(zone->zonemap->FindGround(ground,nullptr)+3.75f-s.z)<3) || !c->CheckLosFN(s.x,s.y,s.z,6)) {
		c->Message(Chat::Yellow,"The cache cannot be reached from here. Try the exact mark. Your map is safe.");
		return;
	}
	auto n=new NPC(def,nullptr,glm::vec4(s.x,s.y,s.z,0),GravityBehavior::Water);
	n->SetEntityVariable("treasure-map",m.id);
	n->SetEntityVariable("treasure-owner",std::to_string(c->CharacterID()));
	n->SetEntityVariable("treasure-site",std::to_string(m.site));
	n->SetEntityVariable("treasure-end",std::to_string(Now()+900));
	entity_list.AddNPC(n,true,true);
	n->AddToHateList(c,100,0,false);
	c->Message(Chat::Yellow,"A guardian rises! You and your pets have 15 minutes. Stay within 120 paces. You may dig again if it escapes.");
}
}

bool Guardian(Mob *mob)
{
	return mob && mob->GetNPCTypeID()>=FirstGuardian && mob->GetNPCTypeID()<FirstGuardian+3 &&
		mob->IsNPC() && !mob->GetEntityVariable("treasure-map").empty();
}

bool Blocked(Mob *a, Mob *b)
{
	if (a==b) { return false; }
	if (!Guardian(a)) {
		if (!Guardian(b)) { return false; }
		std::swap(a,b);
	}
	auto player=Owner(b);
	return !player || a->GetEntityVariable("treasure-owner")!=std::to_string(player->CharacterID());
}

bool Present(NPC *n, Client *c, unsigned site)
{
	if (!c || !Valid(n->GetNPCTypeID()-FirstGuardian,site) || !c->Connected() || c->IsZoning() ||
		c->IsDead() || c->IsHoveringForRespawn() || n->GetDepop() || n->HasOwner() ||
		Now()>=Strings::ToUnsignedBigInt(n->GetEntityVariable("treasure-end"))) { return false; }
	const auto &s=Sites[site];
	return AtSite(c,s,120) && Nearby(s,n->GetX(),n->GetY(),n->GetZ(),120);
}

void Tick(NPC *n)
{
	auto player=entity_list.GetClientByCharID(Strings::ToUnsignedInt(n->GetEntityVariable("treasure-owner")));
	if (Present(n,player,Strings::ToUnsignedInt(n->GetEntityVariable("treasure-site")))) { return; }
	if (player) { player->Message(Chat::Yellow,"The guardian sinks into the earth. Dig again at no charge."); }
	n->Depop();
}

void Defeat(NPC *n, Mob *killer)
{
	auto player=Owner(killer);
	const auto site=Strings::ToUnsignedInt(n->GetEntityVariable("treasure-site"));
	const auto id=n->GetEntityVariable("treasure-map");
	if (!Present(n,player,site) || Blocked(n,killer) || !NightcapLoot::ValidDropID(id)) { return; }
	auto r=database.QueryDatabase(fmt::format(
		"UPDATE nightcap_treasure_maps SET defeated_at=NOW() WHERE map_id='{}' AND active_owner={} "
		"AND site={} AND tier={} AND defeated_at IS NULL",id,player->CharacterID(),site,n->GetNPCTypeID()-FirstGuardian),false);
	if (r.Success() && r.RowsAffected()==1) {
		player->Message(Chat::Yellow,"The guardian's seal splits. Return to the mark and use #treasure claim, or collect from Tessa.");
	} else {
		player->Message(Chat::Yellow,"Check #treasure to see whether the seal broke before digging again.");
	}
}
}

void Client::TreasureMap(uint32 entity, const std::string &text)
{
	using namespace NightcapTreasure;
	if (!zone || !Connected() || !ClientDataLoaded() || IsZoning() || !CharacterID()) { return; }
	const auto action=Strings::ToLower(text);
	const bool tessa=AtTessa(this,entity);
	if (entity && !tessa) { return; }
	try {
		auto m=Read(CharacterID());
		const bool hail=action.rfind("hail",0)==0;
		if (!m.id.empty()) {
			m_treasure_confirm.clear();
			if (action!="dig" && action!="claim") {
				Guide(this,m,action=="hint");
				return;
			}
			if (!Free(this)) {
				Message(Chat::Yellow,"Finish combat and trading, close other interactions and empty your cursor.");
				return;
			}
			if (action=="claim") { Claim(this,m); return; }
			if (!Eligible(m.tier,GetLevel(),NightcapProgression::EffectiveEra(this))) {
				Message(Chat::Yellow,"Your map is saved. Regain its level and expansion access before digging.");
				return;
			}
			Dig(this,m);
			return;
		}
		if (!tessa) {
			Message(Chat::White,"Click the emerald chest in the East Commonlands tunnel at /loc -1780, -53. Hail Tessa Farcoin on the left inside the Gilded Court to buy a map.");
			return;
		}
		if (!Sales(false)) { Message(Chat::Yellow,"Tessa's map case is closed for now."); return; }
		int era=NightcapProgression::EffectiveEra(this);
		if (hail || action=="map" || action=="maps" || action=="help") {
			Message(Chat::Yellow,"Tessa says, 'I lost a boot prying open the first one. Use #treasure to read your chart. No bag slot, no deadline, one hunt at a time.'");
			Message(Chat::White,"Each cache holds a crafting material and equipment, a Type 7 gem or an ornament. A bonus Essence of Ascension may be inside.");
			for (unsigned i=0;i<3;++i) {
				const auto &t=Tiers[i];
				const auto label=Eligible(i,GetLevel(),era) ? Saylink::Silent(Strings::ToLower(t.name),t.name) : std::string(t.name);
				Message(Chat::White,"%s | %u pp | Level %d%s | %u%% Essence | %s",label.c_str(),t.price,t.level,
					t.era ? " + The Road to Kunark" : "",t.essence,Eligible(i,GetLevel(),era) ? "Select for quote" : "Locked");
			}
			return;
		}
		for (unsigned i=0;i<3;++i) {
			if (action!=Strings::ToLower(Tiers[i].name)) { continue; }
			m_treasure_confirm.clear();
			if (!Eligible(i,GetLevel(),era)) { Message(Chat::Yellow,"You need the listed level and expansion access."); return; }
			m_treasure_tier=i;
			m_treasure_confirm=fmt::format("confirm {}",zone->random.Int(100000,999999));
			m_treasure_deadline=Now()+30;
			Message(Chat::Yellow,"Buy one %s map for %u carried platinum? Stay near Tessa and type #treasure %s within 30 seconds.",
				Tiers[i].name,Tiers[i].price,m_treasure_confirm.c_str());
			return;
		}
		if (action.empty() || action!=m_treasure_confirm || Now()>=m_treasure_deadline) {
			Message(Chat::Yellow,"Hail Tessa and select a map for a fresh quote.");
			return;
		}
		m_treasure_confirm.clear();
		const auto tier=m_treasure_tier;
		if (!Eligible(tier,GetLevel(),era) || !Free(this)) {
			Message(Chat::Yellow,"Check eligibility, finish combat, close other interactions and empty your cursor.");
			return;
		}
		if (m_pp.platinum<0 || static_cast<uint32>(m_pp.platinum)<Tiers[tier].price) {
			Message(Chat::Yellow,"You need %u platinum on your person.",Tiers[tier].price);
			return;
		}
		m=Roll(tier);
		if (!Purchase(this,m,static_cast<uint32>(m_pp.platinum))) {
			if (Connected()) { Message(Chat::Yellow,"No purchase confirmed. Check #treasure before requesting a new quote."); }
			return;
		}
		m_pp.platinum-=Tiers[tier].price;
		SendMoneyUpdate();
		RecalcWeight();
		Message(Chat::Yellow,"Tessa takes %u platinum and hands you a sealed chart. Use #treasure anywhere to read it.",Tiers[tier].price);
		Guide(this,m,false);
	} catch (const std::exception &e) {
		LogError("Treasure map error for character [{}]: {}",CharacterID(),e.what());
		Message(Chat::Red,"Tessa cannot verify the ledger. Check #treasure again after service returns.");
	}
}
