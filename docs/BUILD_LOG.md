# Build log

What was built, the decisions I took without asking, and what needs your attention.
Written by Claude while building the pipeline on 2026-12-01.

## 1. What runs

| Stage | Who does it | Input → output | Checked by |
| --- | --- | --- | --- |
| 1. Explore the environment | agent, one per area (`stages/1-explore-env.md`) | MCP tools → `envs/fakelook/catalog/<area>.json` | `synth.catalog check` |
| 2. Propose conventions | agent (`stages/2-propose-rules.md`) | catalog → `rules/<id>.json` | `synth.rules check` |
| 3. Sample worlds and task specs | program (`synth.sample new`) | rules + families → `worlds/<w>/world.json`, `tasks/<t>/spec.json` | — |
| 4. Write a world | agent, one per world (`stages/4-write-world.md`) | world spec → `patch.py`, `evidence.json` | `synth.world check` |
| 5. Write a task | agent, one per task (`stages/5-write-task.md`) | task spec + world → `setup.py`, `instruction.md`, `rubric.json`, `solutions.json` | `synth.accept` |
| 6. Try a task (optional) | a solving model (`synth.solve`) | accepted task → `trials.jsonl` | `synth.judge` |

Results of the first run are in section 4.

## 2. Decisions I took

Each one is a choice you may want to reverse. The reason is given so you can judge it.

| # | Decision | Why | What it costs |
| --- | --- | --- | --- |
| D1 | A **world** is shared by several tasks, and every world has a **twin** with other values for the same rules. Twin tasks reuse the same request. | The precedents are written and checked once per world, so a task costs less. The twin gives the "same request, different history, different correct answer" pair for free. | Two more concepts (world, twin) than "one task = one dataset". |
| D2 | Scopes are only `company` and `team`. | Enough to get "find the right precedents among others that differ". | The design also named `series` and `object type` scopes; not built. |
| D3 | The four **task families** are hand-written (`families/*.json`). | They are few, and they fix what "done" means; I wanted that stable while the rest was built. | Adding a family is manual. An agent stage for it would be the natural next step. |
| D4 | The verifier of a task is `rubric.json`: SQL checks over the before and after database, written by the task agent. One generic judge runs them. | Deterministic, readable, and flexible enough for any family. The agent does not write judge code. | SQL written by an agent can be wrong; the acceptance program is what catches it. |
| D5 | Score: 0 when a core check fails; otherwise the mean over the leaves `core`, one per convention, and `no_collateral`. `success` = all leaves pass. | Simple and the same for every task. | With k=1, doing the job and ignoring the convention scores 0.67. The weights are not calibrated. |
| D6 | Acceptance needs no solving model. It runs, on fresh instances: do nothing (must score 0), the reference (must score 1), a `naive` solution (must fail every convention leaf), and one variant per convention (must fail exactly that leaf). It also checks the request for leaks and that the world's conventions are readable through the tools. | You said verification with a real agent is not needed now. | It proves a task is solvable and correctly graded. It does not prove a model finds it hard. |
| D7 | Evidence is written **directly into the database** by `patch.py` through `synth/world.py`, before the instance starts. | Back-dated mails are impossible through the tools; and it takes seconds. | `add_event` and `add_mail` imitate rows I observed the application write; they are not recorded-and-replayed automatically, as the design proposed. |
| D8 | The tools are not modified. | Agreed with you. | Precedents must be placed where Deborah's default listing shows them, or the task must expect the agent to look into shared calendars. |
| D9 | The grader ignores read marks (`isRead`, unread counts) and the application's log tables. | Opening a mail marks its conversation read; a careful agent would otherwise fail `no_collateral`. | A task about marking mail read would need its own handling. |
| D10 | A rule needs at least two values, both unlike the naive way. | Needed for twins, and it stops "conventions" that the default already satisfies. | — |
| D11 | Stage agents were Sonnet, dispatched one by one with the prompt `Read stages/<n>.md and follow it with <args>`. `workflows/pipeline.js` holds the same logic for batch runs but **has not been run**. | A handful of agents did not need a workflow. | The workflow script is untested. |
| D12 | I probed one parameter myself (`edit_meeting.startDateTime`) and edited the catalog, after the stage-1 agent left it unprobed. | The reschedule family needs it. | The catalog has one entry not written by the stage agent; its `probe` field says so. |
| D13 | Only `calendar` and `mail` were explored. | Enough rules for a first run. | `contacts`, `todo`, `teams`, `drive` have no catalog, so no rule can use them yet (for example "announce the meeting in the team channel"). |

## 3. Changes to the design while building

- **The explore stage became an experiment, not a description.** A parameter is usable only when a probe shows it is writable, readable through a tool, and visible in the database. Tool descriptions were wrong often enough to justify this (section 5).
- **"Evidence reachable" and "evidence identifiable" became one check.** A world's `evidence.json` holds probes: calls of the solving agent's own read tools. A probe passes when it returns enough precedents and all of them show the convention; a contrast probe shows that items outside the scope differ.
- **A rule library entry carries its own SQL condition and leak patterns.** The task agent turns the condition into a rubric leaf; the acceptance program searches the request for the leak patterns.
- **Stage 4 was split in two** (world, then task), see D1.

## 4. First run

(filled in at the end of the build)

## 5. Things to flag

(filled in at the end of the build)
