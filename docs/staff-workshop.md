# Nightcap engineering workshop

## Present the full story

Select **Present full story** on the home page or [start the continuous presentation](case.html#tour). Each slide waits for the presenter. Press **F** for full screen where supported. Use **→** or **Space** to advance and **←** to go back, including across sections. The three tabs let you skip ahead or revisit a part. Copy the current address to resume at the same slide.

| Slides | What to show | Ask the room |
| --- | --- | --- |
| [1–7 · Journey](case.html#tour) | From manual work to a skill, plugin, agent, coordinator and fleet | What did we have to explain twice this week? |
| [8–21 · End-to-end flow](case.html#tour-flow) | Follow one request through ten steps and three decisions. Press **M** on a step to see the full diagram. | Who can say yes, and where does a no send the work? |
| [22–55 · Prismatic Dragonstones](case.html#tour-case) | Follow the swimlanes. Press **R** for the next QA stop and discuss the failure before revealing the fix. | What evidence would let us proceed? |
| [56 · Discussion](case.html#tour-discussion) | Revisit the task named at the start. | What is the smallest change worth trying, and who will test it? |

Distinguish the usual approval path from this release. The owner authorized release early. Player acceptance remained open at review.

**Home** returns to the opening slide. **End** jumps to the discussion. **Esc** returns to the current section’s reference page. **Finish** opens the final event on the swimlane map. For offline use, extract the complete [workshop ZIP](workshop.zip) and open `index.html`.

## Explore at your own pace

Open [the AI-DLC journey](index.html) first. During the first five minutes, select **Skill**, **Plugin** and **Agent fleet**. Ask which earlier stage could handle a routine lookup. Use [the end-to-end map](flow.html) to distinguish how one change travels from how the process evolves over many changes.

## Present the swimlanes on their own

[Start the walkthrough](case.html#present) or select any event on the map and choose **Present from here**. Each handoff waits for you. The outlined event supplied the input. The filled event received it. Read the trigger aloud before discussing the outcome.

Use **←** and **→** to step through the handoffs. **Space** advances. **Home** and **End** jump to the first and last events. Choose a chapter to start there. **M** toggles the full map, **F** requests full screen where supported, and **Esc** returns to the selected event. A browser may use the first Escape to leave full screen. Copy the address to resume at the same event.

Press **R** for the next QA stop. Pause at [the invalid combat setup](case.html#present-fixture) and [the failed release record](case.html#present-receipt). Ask what the team would do. Choose **Show rework** to follow the red return arrow, then continue through verification. End by asking what only a person can confirm.

## Explore the evidence

Start with [the swimlane diagram](case.html#swimlanes). Select the owner decision, follow the red return arrows and ask who can authorize the next action. Compare release approval with the open user check. Use the [one-page map](swimlanes.pdf) on a projector or [open the full image](swimlanes.png).

For a guided example, open [Prismatic Dragonstones](case.html). Ask the team to predict the result at [the release decision](case.html#recovery). Discuss why a successful start was insufficient and which player checks remained open. Choose **Show all steps** to read the whole case or [download the handout](case.pdf).

During the closing five minutes, open **Team exercise**, select a real source of friction and use the [review worksheet](review.md). Pick one change, a negative control and a named owner for the next run. Consider removing a layer as well as adding one.

**30 minutes · December 21, 2026 · Public engineering edition**

Unzip the bundle and open `index.html` in a browser. After the story, select **Full explorer** and then **Staff workshop**. You can also [open the workshop directly](explorer.html#view=5,0). Each case includes a question with a hidden answer and a link into the working example. Pause for predictions before revealing the answer. The file works offline. Reference links need a connection. The PDF is a 12-page reading guide. The two PNGs give the group a shared view of the development and QA paths.

## 0–5 minutes · What should a green test prove?

Ask what an engineer needs after changing the NPC templates. In **MCP lookups**, open `lookup_reload` and compare the request, response and no-action boundary. A successful tool connection used to return an empty list. A warning passed the old test. The revised contract requires useful guidance for `npc_types` and an explicit unknown for `npc_typ` in the negative case.

**Exercise** — Draw the route from skill instructions through the tool call, Model Context Protocol client and local server to a reviewed policy file. Identify which component can provide data, which one can choose the tool, and whether either can restart a zone here.

## 5–10 minutes · Turn an idea into a testable spec

Follow **DS-01**. Ask the team to translate “better loot” into an invariant. A Dragonstone can replace an Opal. One kill cannot produce both. An independent trophy can still drop. Follow the linked implementation, fixture, build and expected observation. Ask why zero drops leave part of the question open.

**Exercise** — Pick a requirement from your own service. Assign an ID, an owner, a concrete success condition, a negative control, the intended target and a test path. Write down one thing a passing test cannot prove.

## 10–15 minutes · Identify which build was tested

Open **SS-01**. The Sale Satchel planner and fixture changed after a recorded release. A passing offline check can coexist with an older receipt. Compare that status with `lookup_qa`. The tool rechecks the local summary inputs. It cannot certify a running server. An independent observation of the target must supply the build and relevant fingerprints.

**Exercise** — Decide what should happen when only the fixture changes. Then try the same reasoning with a stale client. Which evidence can you still reuse?

## 15–25 minutes · Give the reviewer a real chance to disagree

Split into author and reviewer roles. The author supplies the requirement and scoped raw inputs. The reviewer first lists missing evidence without reading the author’s interpretation. Compare the inventory example with **DS-02**. Restoring the inventory fixture established stack handling. It did not demonstrate persistence through reconnect. Matched archived combat data answered a narrower question for a specific encounter.

**Exercise** — Request a verdict, the evidence supporting it and the smallest useful retest. Discuss why 1,410 saved trials and one close encounter do not establish player acceptance.

## 25–30 minutes · Keep the player in the decision

Open **Player QA** and inspect **DS-03**. Read the setup, action and control. Ask what would distinguish a gem that fits in a socket from one that grants a bonus below its level requirement. Do not create or import practice records into the real history. The example has seven open player checks and three independent review gaps.

**Exit ticket** — Each team leaves with one small pilot feature, a named owner, an independent reviewer, one negative control and an explicit human decision. Assign someone to measure time to reproducible evidence, stale results caught before release, and unresolved observations by age. Keep the release decision separate from the test count.


## Using the implementation

See the [engineering branch](https://github.com/frank-grimes-jr/nightcap/tree/engineering) for the public skills, profiles, plugin and verification steps. The bundled site is a historical snapshot. Use fictional examples only. No browser form submits data to a service.
