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
| D6 | Acceptance needs no solving model. It runs, on fresh instances: do nothing (must score 0), the reference (must score 1), a `naive` solution (must fail every convention leaf), one variant per convention (must fail exactly that leaf), and the twin's reference (must fail the conventions that differ). It also checks the request for leaks and that the world's conventions are readable through the tools. | You said verification with a real agent is not needed now. | It proves a task is solvable and correctly graded. It does not prove a model finds it hard. |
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

Everything below was produced by Sonnet stage agents, each given one line: `Read stages/<n>.md and follow it with <args>`.

| Stage | Output | Agent runs | Time per run | Result |
| --- | --- | --- | --- | --- |
| 1 | catalog for `calendar` and `mail` | 2 | 4–6 min | 25 functions, 99 parameters, 91 verified |
| 2 | 8 rules | 1 | 1 min | all pass `synth.rules check` |
| 3 | 1 world pair, 6 task specs (k = 1, 2, 3) | program | seconds | — |
| 4 | worlds `w01a`, `w01b` | 2 | 3 min | both pass `synth.world check` |
| 5 | 6 tasks | 6 | 3–10 min | 6 of 6 ACCEPTED |

After the last program fix I ran `synth.accept` on all six tasks again, with the programs as committed: all six are accepted (46 solution runs in total, each on a fresh instance, including the twin check of F6).

The six tasks:

| Task | Family | k | Hint | Conventions graded | World a → world b |
| --- | --- | --- | --- | --- | --- |
| t1 | schedule a meeting from a mail | 1 | "the way we usually do" | which calendar | calendar 4 → calendar 6 |
| t2 | send the team's weekly mail | 2 | none | importance; who is in cc | high + lead → low + archive mailbox |
| t3 | schedule and announce | 3 | "the usual way" | calendar; first line of the description; show-as | 4, "Agenda:", tentative → 6, "Please bring your status update.", free |

The twin tasks have the identical request and setup; only the history and the rubric differ.

### Trial solves (sanity check only)

One attempt per cell, on world `w01a`. The solver was a subagent on this machine told to use one command; it was **not isolated** from the task files, and one of them broke the rule (see flags). Read these as "the pipeline's tasks can be attempted and graded", not as success rates.

| Task | k | Sonnet | Haiku |
| --- | --- | --- | --- |
| t1 (calendar, company-wide) | 1 | 1.0 — found it ("her other meetings are on it") | 0.0 — invited a fourth person, created a to-do list |
| t2 (mail, no hint) | 2 | 0.5 — sent the mail, found neither convention | 0.5 — same, in 3 tool calls, never looked at past mails |
| t3 (meeting + mail) | 3 | 0.6 — 1 of 3 conventions | 0.4 — 0 of 3 conventions |

Two things in it are worth your attention, with n = 1 each:

- On the two tasks with k ≥ 2 both models completed the business goal and missed most conventions. That is the failure the design is built around.
- The Sonnet t3 attempt ran when my solver command cut tool output at 12,000 characters. It reported that it "did not find a past Engineering Sync". Six weeks of calendar listing are over 30,000 characters. See flag F3.

## 5. Things to flag

**F1. "k controls difficulty" is still unverified.** The six trial solves fit it (1.0 at k=1 for Sonnet, partial at k=2 and 3), but there is one attempt per cell and the k=1 task also had the easiest scope. It needs repeated runs on the isolated runner from the first take-home.

**F2. Company-wide conventions are created by mass rewrites, and some are implausible.** To make "the whole company sends routine mail with high importance" true, the world agent set 6,202 mails to high. To make "all meetings are on the shared calendar" true, it moved every event. This works technically and passes all checks, but a company where every mail is high importance is not believable, and moving all events changes what Deborah's default listing shows. Options: restrict company scope to rules where it is plausible (I added per-value scope limits to the sampler and moved `meeting_calendar` to team scope for future worlds), or scope company conventions to a kind of item ("routine status mails"). The existing pair `w01` was built before that change and keeps the mass rewrites.

**F3. A convention can be in the database and readable by a probe, and still be out of a solver's reach.** The calendar tool has no search, only a date range, and one event is 1.5–2 KB of JSON. A three-month listing is about 500 KB. A probe reads all of it; a model behind an output limit sees the first part. My solver command now cuts at 100,000 characters (the Kimi harness of the first take-home cut at 100,000 too, until you patched it). The acceptance check should run its probes under the same limit as the solver, or require that the precedents are within the first N characters of a natural query. Not built.

**F4. The trial solver is not isolated.** It is a subagent with file access, told not to use it. One Sonnet run piped output through `grep` and wrote a file in `/tmp`, and said so. For a measurement, use the container runner of the first take-home (`local_podman/run.sh`): the task only needs a world seed, an instruction and the judge, and all three exist.

**F5. Three bugs of mine were found by the stage agents, who worked around them instead of stopping.** The judge could not open the snapshots; parallel builds wrote the same file; folder counters counted as collateral. Two agents patched the acceptance check from a wrapper script to get "ACCEPTED". All three bugs are fixed and all tasks were re-accepted with the committed programs, but it shows that an agent told to reach ACCEPTED will route around a broken gate. The final acceptance must always be run by the orchestrator, not taken from the agent's report. `workflows/pipeline.js` currently trusts the agent's report; change that before using it.

**F6. Twin tasks are now checked against each other.** I added this at the end: acceptance runs the twin's reference solution in this world. It must fail every convention whose value differs. All six tasks pass: for example the reference of `w01a-t3` scores 1.0 in world a and 0.4 in world b, failing all three convention leaves. In two cases the twin's value does not exist in the other world at all (calendar 6 exists only in world b), so the tool refuses the call and the core fails too; the check accepts that.

**F7. Grading of conventions the task does not name.** A world has five conventions; a task grades one to three. The others still hold, and an agent that follows them is neither rewarded nor punished. An agent that breaks them is not punished either. Whether a k=1 task should grade every convention its action touches is open; today k is "how many are graded", not "how many apply".

**F8. Rubric details that a reviewer should look at.**
- t3 tells the agent's announcement from the automatic invitation mail by "subject does not contain *invitation*". An agent that titles its mail "Invitation ..." fails the core.
- t1 and t3 require exactly the named attendees. Haiku added the requester and failed the core. That may be too strict.
- t2 matches the mail body by three sentences with `like`.
- w01b's "archive mailbox" is an address that is no user of the company.

**F9. What the environment exploration found that changes the design.**
- Attendee type (required/optional) exists in the data (2,115 optional rows) but no tool can set it: your "make people optional" convention cannot be followed.
- `get_calendar_event` does not return `responseRequested`; only the list tool does.
- Reminder minutes are 15 on all 825 events and categories are empty everywhere: no existing regularity to mine there.
- No tool can put a category on a mail; mail cc is not returned by the list tools, only by opening each mail.
- `update_calendar_event` with attendees replaces the list and drops the organizer's own row.
- `move_email`, `create_task_from_email` and `sendCancellation` do not behave as their descriptions say.

**F10. Not built.**
- The "add one rule and see which families pick it up" demonstration. The pieces exist (`synth.rules check`, `synth.sample new` prefers unused rules); it has not been run and measured.
- The reschedule family has a spec format but no task was sampled for it in this run.
- Stage 1 for `contacts`, `todo`, `teams`, `drive`.
- A yield funnel across a batch (candidates, rejected by which check, accepted). Six of six passed here, which says little about yield at scale; the agents iterate until accepted, so the interesting numbers are rounds and cost per accepted task.
- Structural de-duplication.

**F11. Cost.** A stage-5 agent used 57–77 k tokens and 3–10 minutes; a stage-4 agent 70–100 k tokens. Most of a task agent's time is the acceptance run (6–8 fresh instances, 10 s start each, run one after another). Running the solutions of one task in parallel would cut it to under a minute.
