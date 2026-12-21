---
name: eqemu
description: Route Nightcap EQEmu server, quest, PEQ, cache/reload, and RoF2 questions to the maintained Nightcap development knowledge.
---

# EQEmu / Nightcap compatibility entrypoint

Use `skills/nightcap-development/SKILL.md` and only its
relevant reference for current Nightcap implementation. That is the maintained
knowledge package; update it when Nightcap develops. Prefer the existing
`nightcap-eqemu` read-only lookup tools for content and exact quest bindings
when callable, with local/production explicitly selected.

The earlier monolithic version mixed July assumptions with newer behavior.
Current Nightcap includes canonical per-character spell access, three-pet
management, item reforging, zone-hunt augments, signed client UI patches and
credential-based player access. Source, deployment and owner QA are separate.
The default checkout and local main may lag current worktrees/origin/main.

Production native child exits can restart the complete game runtime. Never
apply local eqlaunch zone-kill recipes to the hosted service. Lua takes precedence over Perl
for global_player; local plugins install in server/plugins. Exact Perl method
names come from bindings, not C++ declarations. Do not modify the protected
Client_RoF2_Dev reference or infer effective item restrictions from raw SQL flags.

If the installed skill is unavailable, read the actual checkout's AGENTS.md,
latest relevant source/release evidence and plugin reload guidance. Do not
substitute the historical THJ blueprint for current state;
its gaps were recorded in July 2026 and many have since been implemented.
