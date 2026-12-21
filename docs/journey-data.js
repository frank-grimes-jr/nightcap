window.journey = {
  "name": "Nightcap",
  "slug": "nightcap",
  "edition": "Project history  /  2026",
  "intro": "We started without shared skills. Repeated questions became instructions, then tools. When the questions grew harder, one coordinator brought specialists together.",
  "historyTitle": "The record behind the journey",
  "scope": "The sequence shows how responsibilities grew. Dates identify the available records. Local file dates are approximate markers, and several roles developed together.",
  "stages": [
    {
      "title": "One request at a time",
      "caption": "A one-off task",
      "question": "What did we have to explain twice?",
      "problem": "We started with no shared skills. A developer could answer a question about an NPC, but the next change meant finding the right scripts, tables and runtime assumptions all over again.",
      "change": "The first step was to keep the player goal and conditions for success together. When the same investigation recurred, we wrote down the checks another person would need to repeat it.",
      "keep": "For a one-time question, answer it and cite the source. Turn the answer into a skill when someone has to reconstruct the same procedure.",
      "proof": "The owner recalls the starting point. The June 19 initial commit contains no tracked SKILL.md files. Git cannot tell us what an individual had installed.",
      "source": "June 19 · Initial source",
      "url": "https://github.com/frank-grimes-jr/nightcap/commit/d7c8e3407ee4afe5ffdf4556c1c6ebf1ab7dec88",
      "deep": "0,0",
      "owner": "Owner and developer"
    },
    {
      "title": "A skill remembers the fix",
      "caption": "Repeated procedure",
      "question": "What should the next session remember?",
      "problem": "A quest could fail even when a method existed in C++. A developer had to know which method the scripting language actually exposed. Guessing the name could break a player interaction.",
      "change": "The team recorded the lesson in the EQEmu skill. Check the registered Perl binding before writing the call. That gave the next session a specific check it could repeat.",
      "keep": "Keep judgment, prerequisites and warnings in the skill. Add a tool when the answer depends on frequently changing facts or repeated manual searches.",
      "proof": "The July 13 change tracked four Claude Code project skills. A second commit that day added QA findings about bindings, instances and reloads. These are the first tracked copies.",
      "source": "July 13 · QA update",
      "url": "https://github.com/frank-grimes-jr/nightcap/commit/cc373eb65a6af28caab4236c2be93941919c4db9",
      "deep": "3,0",
      "owner": "Skill author"
    },
    {
      "title": "A plugin checks the facts",
      "caption": "Repeated lookup",
      "question": "Which part should a tool do?",
      "problem": "A skill could explain how to check an item or script binding. It still left a person or model to repeat the search, choose the right environment and interpret partial matches.",
      "change": "We kept the routing skill and packaged it with a read-only MCP server. The skill selects a question. The plugin connects the client to a handler such as lookup_quest_api or lookup_reload. The handler returns evidence.",
      "keep": "Stop at a tool if the input and expected result are clear. An agent helps when several results must be weighed against an uncertain claim.",
      "proof": "The local server file dates to October 11. That is a workstation record, not an exact first-use date. The December publication exposes eight tools, including QA status.",
      "source": "Inspect the MCP plugin",
      "url": "https://github.com/frank-grimes-jr/nightcap/tree/engineering/plugins/nightcap-eqemu",
      "deep": "2,4",
      "owner": "Plugin maintainer"
    },
    {
      "title": "An agent owns one question",
      "caption": "A judgment call",
      "question": "Who can challenge an assumption?",
      "problem": "Having more facts did not settle whether a build was legal, whether an item could be earned or why a spell never landed. Those questions require different expertise.",
      "change": "We gave a specialist one bounded question, approved inputs and a return format. For example, an inventory reviewer can verify the last valid stack and overflow, then identify a missing reconnect test.",
      "keep": "Use one reviewer when one claim is disputed. Ask for the smallest retest and a counterexample. Keep the implementation author out of the initial verdict.",
      "proof": "The published inventory profile is read-only. In SS-01 the fixture proved capacity and overflow. The review left persistence open. A clear limit was a useful outcome.",
      "source": "Read the inventory profile",
      "url": "https://github.com/frank-grimes-jr/nightcap/blob/engineering/agents/nightcap_inventory_auditor.toml",
      "deep": "6,4",
      "owner": "Independent specialist"
    },
    {
      "title": "A coordinator holds the plan",
      "caption": "Interdependent work",
      "question": "Who owns the shared state?",
      "problem": "Kunark balance testing had several moving parts. If two analysts changed the same character or fixture, the team could no longer explain why two fights ended differently.",
      "change": "The Kunark director freezes the revision, control, builds and seeds. The director assigns bounded questions, reconciles conflicts and owns any authorized retest and restoration. Analysts inspect the same snapshot.",
      "keep": "Only add coordination when dependencies, ordering or shared state need one owner. The director cannot grant itself deployment authority or substitute for the owner’s verdict.",
      "proof": "The December 16 study records the controlled comparison. The director profile documents the division of responsibility. These roles evolved together.",
      "source": "Read the director brief",
      "url": "https://github.com/frank-grimes-jr/nightcap/blob/engineering/agents/kunark_director.toml",
      "deep": "1,3",
      "owner": "Kunark director"
    },
    {
      "title": "A fleet tests competing explanations",
      "caption": "Independent questions",
      "question": "What can safely run in parallel?",
      "problem": "A difficult encounter might reflect equipment, illegal AA spending, a bad rotation or a boss mechanic. A single broad review can miss a flaw shared by the author and the test setup.",
      "change": "One director gives the same frozen evidence to four specialists covering equipment, AA rules, combat and encounters. An independent auditor checks the raw rows and controls. The director resolves disagreements with a targeted retest.",
      "keep": "Use the full fleet only when the questions are independent and the coordinator can review the answers. For an item lookup, go straight back to the plugin.",
      "proof": "The recorded matrix contains 47 plans × 6 dragons × 5 seeds. The verifier reconciles 1,410 outcomes. Matching the planned keys demonstrates coverage. Player experience still needs a person.",
      "source": "Inspect the trial matrix",
      "url": "https://github.com/frank-grimes-jr/nightcap/tree/engineering/study",
      "deep": "4,1",
      "owner": "Director + four specialists + auditor"
    }
  ],
  "history": [
    [
      "Jun 19",
      "Baseline",
      "The first tracked source snapshot has no skill files.",
      0,
      "https://github.com/frank-grimes-jr/nightcap/commit/d7c8e3407ee4afe5ffdf4556c1c6ebf1ab7dec88"
    ],
    [
      "Jul 13",
      "Reusable method",
      "Four project skills entered Git. QA improved the EQEmu instructions the same day.",
      1,
      "https://github.com/frank-grimes-jr/nightcap/commit/189ca9fbe7b35518bf5f3d02228afc48dd22517a"
    ],
    [
      "Oct 11",
      "Tooling trace",
      "The local server file carries this creation date. The linked public package is a later snapshot.",
      2,
      "https://github.com/frank-grimes-jr/nightcap/tree/engineering/plugins/nightcap-eqemu"
    ],
    [
      "Nov 22",
      "Specialist roles",
      "Local profile dates show worldbuilding and Blender roles. They do not establish first use.",
      3,
      "https://github.com/frank-grimes-jr/nightcap/tree/engineering/agents"
    ],
    [
      "Dec 16",
      "Coordinated trials",
      "The Kunark study documents the rotation correction. Profiles define the director and reviewers.",
      5,
      "https://github.com/frank-grimes-jr/nightcap/commit/934115f7a2dcbcceefcdf07e5fa8f61c5818fe3d"
    ],
    [
      "Dec 21",
      "Learn from review",
      "A narrower reviewer pattern covers inventory, progression and balance. Three claims still need controls.",
      3,
      "https://github.com/frank-grimes-jr/nightcap/blob/engineering/evidence/reviews.json"
    ]
  ],
  "labs": [
    [
      "A misleading combat test",
      "The balance test needed a better rotation.",
      "Melee actions crowded out a usable slow spell. A weak result made the character build look like the likely cause.",
      "Changing the controller raised slow attempts from 2 to 38 across 30 fights at 800 ms. The tested build stayed fixed.",
      "Separate attempts from successful casts. Check the controller before changing gameplay balance.",
      "Read the paired study",
      "https://github.com/frank-grimes-jr/nightcap/commit/934115f7a2dcbcceefcdf07e5fa8f61c5818fe3d"
    ],
    [
      "A green test with no answer",
      "The lookup test needed a stronger assertion.",
      "The reload lookup returned a warning and no guidance. The smoke test still passed because it checked safety alone.",
      "The team moved mappings into a reviewed policy and tested a known table, a typo and both environment labels.",
      "Require one meaningful result for npc_types. Reject a guessed mapping for npc_typ. Neither request may execute a reload.",
      "Inspect the regression test",
      "https://github.com/frank-grimes-jr/nightcap/blob/engineering/plugins/nightcap-eqemu/tests/smoke_mcp.py"
    ],
    [
      "A claim too broad for its test",
      "A smaller review exposed a missing check.",
      "A stack test showed that the Sale Satchel handled overflow. It could not show what survived a reconnect.",
      "The independent reviewer separated capacity from persistence. The latter remained unverified even after the fixture was restored.",
      "Give the reviewer raw inputs first. Require a reconnect control only when the claim includes persisted state.",
      "Inspect the review register",
      "https://github.com/frank-grimes-jr/nightcap/blob/engineering/evidence/reviews.json"
    ]
  ]
};
