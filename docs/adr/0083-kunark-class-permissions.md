# 0083 · Kunark spell access by held class

Accepted for the test candidate, December 12, 2026.

Some spell IDs span a Classic assignment and a later assignment. An ID-only
grant would leak later spells to other classes. Keep the existing compatibility
check for original requirements through 50 and use an explicit reviewed tuple
of ID, class and level above 50. The personal ceiling still applies. Keep the
release lock independent. Offer Beastlord and Berserker progression via scoped
stock spawns without editing shared loot tables or existing quests.

Consequences include a second generated header, review of every catalog change,
and the need for an isolated expansion rehearsal. See the
[decision ledger and QA](../spells/kunark/README.md).
