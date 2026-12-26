#pragma once
#include "aa_path_grants.h"

// The AA catalog uses bit N for class N. Only the sixteen original class
// masks have donor catalogs. Cairnwright can still be the primary class.
namespace NightcapAAPaths {
struct Pair {
	int second = 0;
	int third = 0;

	bool Active() const { return second != 0 || third != 0; }
	bool Valid(int primary) const {
		return primary >= 1 && primary <= 17 && second >= 1 && second <= 16 &&
			third >= 1 && third <= 16 && primary != second && primary != third && second != third;
	}
	// A source contributes exactly one reviewed family at a time. No-argument
	// callers (including Archetype prerequisite waivers) see full classes only.
	unsigned Access(unsigned held, int family, int ordinal, unsigned classes) const {
		if (!Active() || family <= 0 || ordinal <= 0 || (held & classes)) { return held; }
		// The original all-class catalog predates Cairnwright. Preserve the
		// universal lines that a Cairnwright with two paths already qualified for.
		if (classes == 0x1fffeu) { return held | (1u << second); }
		const auto grant = Lookup(family);
		// Nightcap's existing AA policy checks each rank independently.
		const bool allowed = grant.source == second || (grant.source == third && grant.affinity);
		if (!allowed || classes != (1u << grant.source)) { return held; }
		return held | classes;
	}
	bool CanChange(int primary, bool has_record, Pair next) const {
		if (!next.Valid(primary)) { return false; }
		if (!has_record) { return !Active(); }
		// One replacement per confirmation. No migration from normal multiclass.
		return Valid(primary) && ((second == next.second) != (third == next.third));
	}
};
}
