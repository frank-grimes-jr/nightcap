#pragma once

#include "zone/kunark_hole.h"
#include "common/content/world_content_service.h"
#include "zone/zone.h"

namespace KunarkHole {
inline bool Enabled(Zone *z)
{
	return z && z->GetZoneID() == 39 && Active(z->GetZoneID(), z->GetInstanceID(),
		z->GetInstanceVersion(), WorldContentService::Instance()->GetCurrentExpansion());
}
}
