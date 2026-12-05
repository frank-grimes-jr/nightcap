// Included by client.cpp so both the native Tracking window and the map use the
// same server-owned visibility and rank checks.
float Client::AwarenessRange()
{
	const auto rank = GetAAByAAID(NightcapAwareness::Family);
	if (!rank) {
		return 0;
	}
	uint16 multiplier = 0;
	for (auto held : GetMulticlassList()) {
		multiplier = std::max(multiplier, GetClassTrackingDistanceMultiplier(held));
	}
	return NightcapAwareness::Range(rank, GetSkill(EQ::skills::SkillTracking), multiplier);
}

bool Client::CanSenseNPC(Mob* mob, float radius)
{
	if (radius <= 0 || !mob || !mob->IsNPC() || mob->IsCorpse() || !mob->IsTrackable() ||
		!mob->IsTargetable() || mob->GetHP() <= 0 || mob->IsInvisible(this)) {
		return false;
	}
	const auto body = mob->GetBodyType();
	return body != BodyType::NoTarget && body != BodyType::NoTarget2 && body != BodyType::Special &&
		DistanceNoZ(GetPosition(), mob->GetPosition()) <= radius;
}

float Client::NativeTrackingRange()
{
	const auto multiplier = GetClassTrackingDistanceMultiplier(GetClass());
	const auto skill = GetSkill(EQ::skills::SkillTracking);
	return multiplier && skill ? std::max(300.0f, static_cast<float>(skill) * multiplier) : 0.0f;
}

bool Client::WithinNativeTrack(Mob* mob, float radius)
{
	return radius > 0 && mob && mob != this && mob->IsTrackable() && !mob->IsInvisible(this) &&
		DistanceNoZ(GetPosition(), mob->GetPosition()) <= radius;
}

bool Client::SendAwarenessTrackingList()
{
	const float radius = AwarenessRange();
	const float native_radius = NativeTrackingRange();
	std::vector<Mob*> contacts;
	for (const auto& entry : entity_list.GetMobList()) {
		auto* mob = entry.second;
		if (WithinNativeTrack(mob, native_radius) || CanSenseNPC(mob, radius)) {
			contacts.push_back(mob);
		}
	}
	std::sort(contacts.begin(), contacts.end(), [](Mob* a, Mob* b) {
		return a->GetSpawnTimeStamp() > b->GetSpawnTimeStamp();
	});
	EQApplicationPacket packet(OP_Track, sizeof(Track_Struct) * contacts.size());
	packet.priority = 6;
	auto* row = reinterpret_cast<Track_Struct*>(packet.pBuffer);
	for (auto* mob : contacts) {
		row->entityid = mob->GetID();
		row->distance = DistanceNoZ(GetPosition(), mob->GetPosition());
		row->level = mob->GetLevel();
		row->is_npc = !mob->IsClient();
		strn0cpy(row->name, mob->GetName(), sizeof(row->name));
		row->is_pet = mob->IsPet();
		row->is_merc = mob->IsMerc();
		++row;
	}
	QueuePacket(&packet);
	return true;
}

void Client::OpenAwarenessMap(uint32 page)
{
	using namespace NightcapAwareness;
	m_awareness_selection = {};
	const auto radius = AwarenessRange();
	if (radius <= 0) {
		Message(Chat::Skills, "Purchase Situational Awareness to map nearby NPCs.");
		return;
	}
	std::vector<std::pair<float, Mob*>> contacts;
	for (const auto& entry : entity_list.GetMobList()) {
		auto* mob = entry.second;
		if (CanSenseNPC(mob, radius)) {
			contacts.emplace_back(DistanceNoZ(GetPosition(), mob->GetPosition()), mob);
		}
	}
	std::sort(contacts.begin(), contacts.end(), [](const auto& a, const auto& b) {
		return a.first == b.first ? a.second->GetID() < b.second->GetID() : a.first < b.first;
	});
	const unsigned pages = std::max(1u, (static_cast<unsigned>(contacts.size()) + PageSize - 1) / PageSize);
	if (page < 1 || page > pages) {
		Message(Chat::Skills, "Choose an awareness map page from 1 to %u.", pages);
		return;
	}
	const auto first = (page - 1) * PageSize;
	const auto end = std::min<size_t>(contacts.size(), first + PageSize);
	std::array<std::string, Cells * Cells> grid{};
	grid[(Cells * Cells) / 2] = "+";
	std::ostringstream legend;
	std::string selection_links;
	for (size_t i = first; i < end; ++i) {
		const auto& [distance, mob] = contacts[i];
		const auto slot = i - first;
		auto& cell = grid[Cell(mob->GetY() - GetY(), radius) * Cells + Cell(mob->GetX() - GetX(), radius)];
		if (!cell.empty()) {
			cell += ",";
		}
		cell += std::to_string(slot + 1);
		m_awareness_selection.contacts[slot] = {mob->GetID(), mob->GetNPCTypeID(), mob->GetSpawnTimeStamp()};
		std::string name;
		for (char ch : std::string(mob->GetCleanName())) {
			switch (ch) {
			case '&': name += "&amp;"; break;
			case '<': name += "&lt;"; break;
			case '>': name += "&gt;"; break;
			default: name += ch; break;
			}
		}
		legend << slot + 1 << "  " << name << " (" << std::lround(distance) << " units)<br>";
		if (!selection_links.empty()) {
			selection_links += "  ";
		}
		const auto number = std::to_string(slot + 1);
		selection_links += Saylink::Silent("#awareness target " + number, number);
		if (slot == 3 || i + 1 == end) {
			Message(Chat::Skills, "Select an awareness map number: %s", selection_links.c_str());
			selection_links.clear();
		}
	}
	std::ostringstream body;
	body << "North up. + marks you. Range " << std::lround(radius) << " units. Page "
		<< page << " of " << pages << ".<br><table>";
	for (int y = 0; y < Cells; ++y) {
		body << "<tr>";
		for (int x = 0; x < Cells; ++x) {
			const auto& cell = grid[y * Cells + x];
			body << "<td>" << (cell.empty() ? "." : cell) << "</td>";
		}
		body << "</tr>";
	}
	body << "</table><br>";
	if (contacts.empty()) {
		body << "No visible, trackable NPCs are in range.";
	} else {
		body << legend.str() << "<br>Click a number in chat or use #awareness target N. Refresh with #awareness.";
	}
	if (pages > 1) {
		body << "<br>Use #awareness PAGE for more NPCs.";
	}
	m_awareness_selection.zone = GetZoneID();
	m_awareness_selection.instance = GetInstanceID();
	m_awareness_selection.expires = std::chrono::steady_clock::now() + std::chrono::minutes(1);
	SendPopupToClient("Situational Awareness", body.str().c_str());
}

void Client::SelectAwarenessContact(uint32 slot)
{
	using namespace NightcapAwareness;
	const auto& map = m_awareness_selection;
	if (!slot || slot > PageSize || map.zone != GetZoneID() || map.instance != GetInstanceID() ||
		std::chrono::steady_clock::now() >= map.expires) {
		Message(Chat::Skills, "Open #awareness and choose a numbered NPC from the current page.");
		return;
	}
	const auto& contact = map.contacts[slot - 1];
	Mob* mob = contact.id ? entity_list.GetMob(contact.id) : nullptr;
	if (!CanSenseNPC(mob, AwarenessRange()) || mob->GetNPCTypeID() != contact.npc_type ||
		mob->GetSpawnTimeStamp() != contact.spawned) {
		Message(Chat::Skills, "That NPC is no longer on your awareness map. Refresh with #awareness.");
		return;
	}
	SetTrackingID(contact.id);
	m_awareness_tracked = contact;
	SendPath(mob);
	// RoF2 rejects mouse targets beyond the zone clip plane. Keep the path and
	// tracking directions there without issuing a target request the zone rejects.
	if (DistanceSquared(GetPosition(), mob->GetPosition()) <= zone->newzone_data.maxclip * zone->newzone_data.maxclip) {
		SendTargetCommand(contact.id);
	}
	Message(Chat::Skills, "You begin tracking %s.", mob->GetCleanName());
}
