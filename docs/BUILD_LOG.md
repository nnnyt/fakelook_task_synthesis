# Build log

What was built, what the runs showed, the decisions I took without asking, and what
needs your decision. Written by Claude. The first section is the current build; the sections after it are about earlier pipelines. Section 0 is the third build; section 1 to 6 are about the second build
(run `v2`, 2026-12-03); section 7 is a short record of the first build (run `v1`,
2026-12-01), whose full log is in git at commit `225911b`.

The design is in [DESIGN.md](DESIGN.md).

## Sixth build (run `v6`, 2026-12-07): read this first

A check before the pipeline is frozen. After the discussion of run v5 the evidence check
was simplified, and four tasks were run through every stage. The account, with the
answer to "what is still wrong if this is the final pipeline", is
[runs/v6/report.md](../runs/v6/report.md).

| Decided in the discussion | What changed |
| --- | --- |
| One way from the request to the precedents is enough; no "two ways of looking", no "last week and last two months" | `evidence.json` holds, per convention, a mark that says what a precedent looks like in a tool's result. The discovery path is the only reading that is run. `synth.world check` is gone; acceptance does the whole check. |
| Whether the evidence can be reached is a matter of design, not of a trial | The review skill says so. A trial and its review look for what design could not foresee. |
| No k=0 tasks, no tasks on the "condition not met" side | Nothing to change; recorded in DESIGN.md section 9. |

What the run showed: four specs, four tasks written and accepted at once, three kept in
review. One was rejected: its discovery path searched for a word that the author knew
would match, while the wording of the request (which the model used) found no
precedent. Both skills now say that the one way must be the plain look that the
request's own wording leads to. The task was written again and kept; in its second
trial the model found the precedents and followed that convention.

Not started, by your decision: the batch script, the formal runs in an isolated
environment, the score formula.

## Fifth build (run `v5`, 2026-12-04)

After your review of run v4 the pipeline was restructured and run again from stage 3
(stages 1 and 2 were not run again: the catalogs, the recipes and rule set `v1` are
used as they were). The design is [DESIGN.md](DESIGN.md) v0.8; section 9 lists what
needs your decision and what needs your review. The account of the run is
[runs/v5/report.md](../runs/v5/report.md). The outputs of run v4 are in
`archive/pipeline-v4/`.

| Your point | What changed |
| --- | --- |
| The default should carry a light hint | `--hint-rate` is 1.0 by default. The hint says that there is a usual way, never what it is. |
| Planning tasks after the world looks wrong; a k=2 task in a world of 4 conventions may fall under the other two | **One world per task.** Stage 3 draws k and then k rules for each task; the task's world shows exactly these k conventions, and acceptance wants, for every convention, a wrong solution that fails only it. The stages "sample worlds", "write world" and "plan tasks" are gone; one agent writes the history and the task together. Why this and not "one agent writes a world and several tasks": DESIGN.md section 5. |
| Use a representative model's attempt as evidence, and review the task with it | Two new stages. Stage 6: a small model (Haiku) tries the task once through the tools; the program keeps every call, every changed row and, per convention, how many precedents it saw. Stage 7: a fresh agent reviews the task with that record and rejects only for a fault of the task that the record shows. |
| Are there more than six areas? | No. 91 of the 93 tools fall into the six areas; the other two are login and logout. The database has tables that no tool reads (storyline posts, sections, presence); they are out of the solver's reach. `areas.json` stays hand-given configuration. |
| Difficulty is not only k | Agreed and stated in the design; k is the knob used at generation. |
| Is an orchestrator a stage? | No. `stages/0-orchestrate.md` became `RUNNING.md`: the discipline of whoever starts the stages. |

What the run showed: 10 specs (k 1 to 3), 10 tasks written and accepted at once. The
review rejected 3 with evidence: two tasks where the one item the request points to
carries the conventions' answer (one of them had a full score in its trial), and one
grader that failed a correct answer for one more sentence in a task's body. Each time
the skill was changed and a fresh agent wrote the task again from its spec. Three tasks
on which the model scored 0 or 0.2 were kept, because the record showed the model's own
mistakes.

## Fourth build (run `v4`, 2026-12-03)

After your review of run v3 the pipeline was redesigned and run again from nothing. The
design is [DESIGN.md](DESIGN.md) (it describes only the current pipeline; section 9 lists
what needs your review). The account of the run is
[runs/v4/report.md](../runs/v4/report.md). Everything below this section is about the
earlier pipeline, whose outputs are in `archive/pipeline-v3/`.

| Your point | What changed |
| --- | --- |
| `ENVIRONMENT.md` and `world.py` were about the calendar only | `world.py` has general row methods and nothing about any area. Stage 1 now writes, for every kind of object of its area, a **recipe** that puts a past item into the database, and the check tries each recipe on a real instance. `ENVIRONMENT.md` says how to work with the environment and holds no area knowledge. What a grader ignores also comes from stage 1 (`ignore`). |
| Explore every area once | All six areas explored: 40 functions, 185 parameters (163 verified), 15 recipes. |
| No hand-written families; propose rules per area | `families/` is gone. One agent per area reads its area's full catalog and proposes rules freely. Rule sets are versions (`rules/v1/`: 26 rules from six areas). |
| No hard-coded item kinds or quotas in the sampler | Worlds are drawn at random; options narrow the draw (areas, kinds, rules, teams, number of conventions, k). Tasks are planned after a world is written, from the kinds of item its writer declared. |
| No twin worlds | Removed. A request may not hint at any value of its rules; `naive` must fail every convention. |
| Feasibility is "the evidence comes back through the tools", not "the strongest model succeeds" | The feasibility stage is removed. Readability is checked mechanically by the world's probes and the task's discovery path, both through the MCP tools with results cut off as for a solver. `synth.trial` remains as a measurement tool. |
| The rubric should be code | A task's grader is `verify.py` with one function; `rubric.json` and its interpreter are gone. |

## 0. Third build (run `v3`, 2026-12-03)

After your review of run v2 the pipeline was changed in five ways and run again from
nothing. The full account of the run, in Chinese, is
[runs/v3/report.md](../runs/v3/report.md); the whole pipeline with every skill is on
the page built by `docs/build_page.py`.

| Change | Why |
| --- | --- |
| **A feasibility attempt** after acceptance: a fresh agent that has seen nothing gets the instruction and the tools, is told to look at how things were done before, and does the task. Only tasks it does in full are usable; others go back to stage 5 once with its trace, or are dropped. | Acceptance proves a task is consistent. It cannot prove that a newcomer can do it; the writer knows the answer. |
| **Probes see what a solver sees.** A result over 100,000 characters is cut off for the probe too. Every convention needs at least two ways of looking; with a date-range tool, one for the last week and one for the last two months; each must show 3 precedents. Precedents are in every week of the last two months. | In run v2 a solver asked for six weeks of calendar, got the oldest ten days, and saw nothing. The data must be where any look finds it. |
| **A second step needs a lead** (rule skill, world skill): its trace turns up in the same look as the item, or every past item points to it. | In run v2 nobody ever opened the team channel. |
| **One agent writes a pair** of twin worlds, and one agent a pair of twin tasks. | Every twin problem of run v2 came from two agents writing the two halves. |
| **Orchestration rules** (`stages/0-orchestrate.md`): never edit a stage's output; when an output is not good enough, change the skill or the check and run the stage again from nothing; a stage that cannot do its job writes `reject.json`. | In run v2 I edited two rules by hand and resumed agents with corrections. A pipeline that needs that cannot be handed over. |

Result: 12 rules, 2 pairs of twin worlds, 16 tasks, all 16 usable. 12 were done in
full at the first feasibility attempt; 1 exposed a judge bug; 4 (two pairs) went back
to stage 5 with feedback and were then done in full. Stage 4 was run twice, because the
first two agents lowered a probe's minimum to pass the check; the check now refuses
that. Nothing was edited by hand.

Still open, for your decision: the trial solver is not isolated; the feasibility prompt
tells the agent to look, so it measures "can be done", not "will be done unprompted";
a calendar week sits just under the 100,000-character limit; the score formula.

Sections 1 to 6 below describe run v2 and are kept as the record of what led to these
changes.

## 1. What runs

| Stage | Who does it | Input → output | Checked by |
| --- | --- | --- | --- |
| 1. Explore the environment | agent, one per area (`stages/1-explore-env.md`) | MCP tools → `envs/fakelook/catalog/<area>.json` | `synth.catalog check` |
| 2. Propose conventions | agent (`stages/2-propose-rules.md`) | catalog → `rules/<id>.json` | `synth.rules check` |
| 3. Sample worlds and task specs | program (`synth.sample new`) | rules + families → `runs/<run>/worlds/<w>/world.json`, `runs/<run>/tasks/<t>/spec.json` | — |
| 4. Write a world | agent, one per world (`stages/4-write-world.md`) | world spec → `patch.py`, `evidence.json` | `synth.world check` |
| 5. Write a task | agent, one per task (`stages/5-write-task.md`) | task spec + world → `setup.py`, `instruction.md`, `rubric.json`, `solutions.json` | `synth.accept` |
| 6. Try a task | a solving model (`synth.solve`) | accepted task → `trials.jsonl`, `trials/*.jsonl` | `synth.judge` |

## 2. Run v2

All stage agents were Sonnet, each given one line: `Read stages/<n>.md and follow it with <args>`.

| Stage | Output | Result |
| --- | --- | --- |
| 1 | catalogs for `calendar`, `mail`, `teams` | 31 functions, 125 parameters, 110 verified; every read tool has its reading cost |
| 2 | 12 rules | 6 value, 3 conditional, 3 process |
| 3 | 2 pairs of twin worlds (Engineering, Product), 12 task specs | k = 1, 1, 2 in the Engineering pair; 3, 3, 3 in the Product pair |
| 4 | 4 worlds | all pass `synth.world check` |
| 5 | 12 tasks | 12 of 12 accepted, in my own re-run of `synth.accept` at the end |
| 6 | 14 trial solves on the 6 tasks of the `a` worlds | section 4 |

The twelve tasks (each row is a pair of twins with the identical instruction):

| Tasks | Family | k | Hint | Conventions (kind) |
| --- | --- | --- | --- | --- |
| w01a-t1, w01b-t1 | schedule and announce | 2 | as usual | start offset (value); confirmation mail after scheduling (process) |
| w01a-t2, w01b-t2 | send the team's routine mail | 1 | none | copy the sent mail into the team's folder (process) |
| w01a-t3, w01b-t3 | reschedule | 1 | as usual | start offset (value) |
| w02a-t1, w02b-t1 | schedule from a request | 3 | none | reminder for long meetings (conditional); which calendar (value); announce in the team's channel (process) |
| w02a-t2, w02b-t2 | send the team's routine mail | 3 | as usual | importance of reminders (conditional); who is in cc (value); subject tag (value) |
| w02a-t3, w02b-t3 | schedule and announce | 3 | none | the same three as t1 |

For every pair, the reference solution of one twin, run in the other twin's world, does
the job and fails exactly the conventions whose values differ (for example 0.4 instead
of 1.0 on the k = 3 tasks).

## 3. What the new checks caught

The point of this run was to see whether the pipeline finds its own bad output. These
are the cases where a check stopped an agent, or an agent stopped on a real problem. In
each, the fix went into a skill or a program, not into the one task.

| # | Caught by | What was wrong | Fix to the pipeline |
| --- | --- | --- | --- |
| C1 | first sampling | Four rules listed "move a meeting" as their function, though moving a meeting does not decide its calendar, title or attendees. Such a task is passed by the careless solution. | Stage 2 skill: list a function only when doing it puts the convention at stake. |
| C2 | `synth.world check` (w02b) | A convention "announce in the team's General channel": the channel has 822 messages in the month and the read tool returns the newest 50. No precedent can be read. The agent stopped and reported. | The rule's value became a quiet channel; stage 2 skill tells the author to read the catalog's reading cost. |
| C3 | twin check (w01b-t2) | Both twin worlds had one custom folder with the same id under two names. The same action was right in both; the "convention" was "use the only folder there is". Same for the channels of w02. | Stage 4 skill: every object that any value of a rule names exists in both twins, with the same ids; history decides which one is used. |
| C4 | discovery check (w01b-t3) | The meeting to be moved was copied from the twin and started at the twin's minute, so it contradicted this world's precedents. | Stage 5 skill: an item of the team's kind that `setup.py` makes follows the world's conventions; the twin copies the request, not such an item. |
| C5 | twin check (w01b-t3) | The twin's reference used the numeric id of the meeting, which differs between worlds. | `setup.py` returns ids by name; solutions say `$meeting`. |
| C6 | task agent (w02b-t2), before writing | The request named a recipient who is the "lead in cc" of the twin world. | Stage 5 skill: the first writer of a pair reads both worlds. |
| C7 | discovery check (w01a-t2, w02a-t2) | The path started with the sender's mail address, which the instruction does not give. | None needed; the agents changed the path to search by name. |

## 4. Trial solves

One or two attempts per cell, with a subagent on this machine as the solver (not
isolated). One tool result is cut at 100,000 characters, as in the Kimi CLI. Read these
as a check that the tasks can be attempted and graded, and for what the traces show; they
are not success rates.

| Task | k | Sonnet | Haiku |
| --- | --- | --- | --- |
| w01a-t1 schedule and announce | 2 | 0.75, 0.75: confirmation mail found and sent; start offset missed | 0.5: both missed |
| w01a-t2 routine mail | 1 | 0.0: core failed | 0.0: core failed (sent nothing, asked who the team is) |
| w01a-t3 reschedule | 1 | 0.67: missed | 0.33: missed, and changed something else |
| w02a-t1 schedule | 3 | 0.6, 0.4: 1 and 0 of 3 | 0.4: 0 of 3 |
| w02a-t2 routine mail | 3 | 0.8: 2 of 3 | 0.6: 1 of 3 |
| w02a-t3 schedule and announce | 3 | 0.6: 1 of 3 | 0.4: 0 of 3 |

No attempt followed every convention.

For each convention that an attempt missed, `synth.solve` counts how many of its
precedents were in the results the solver got (it applies the world's probes to the
solver's own tool results):

| Why | Missed conventions | Meaning |
| --- | --- | --- |
| saw none | 20 of 24 | the solver read no past item of the kind |
| saw one or two | 3 of 24 | |
| saw three or more | 1 of 24 | the evidence was in its results and it did not follow it |

Three things from the traces (kept for the last two attempts only, see F9):

- **The usual attempt does not look back at all.** It reads the request mail, lists the
  calendar of the target day to find a free slot, and acts: 4 to 5 tool calls, 12,000
  characters. This is the behaviour the tasks are meant to train against.
- **One attempt looked and the limit hid the evidence.** Sonnet on w01a-t1 asked for the
  calendar from 1 September to today: 571,686 characters. It got the first 100,000,
  which is the first days of September, because the list is oldest first. The recent
  precedents were not in it. It did find the confirmation mails, by a mail search.
- **A convention can be guessed.** One of two Sonnet attempts on w02a-t1 put the meeting
  on the "Work Calendar" with no precedent in its results; the other used the default
  calendar. The twin world (where the Team Calendar is right) is what makes such a
  guess wrong half of the time.

## 5. Decisions I took

| # | Decision | Why | What it costs |
| --- | --- | --- | --- |
| D1 | Output of a run is in `runs/<run>/` (worlds, tasks, a copy of the rules, `run.json`); `runs/CURRENT` names the run the programs work on. Run v1 was moved there. | Your suggestion, extended to worlds because tasks depend on them. | — |
| D2 | k is not sampled per task. A task needs every convention of its world that is about its work; the sampler sets how many conventions each kind of item gets (1 to 3). | Follows from "k is the number of conventions the task needs". | k and the family are tied inside one world: in a world, all scheduling tasks have the same k. |
| D3 | A rule says which kinds of item it is about (`applies_to.items`); the kinds are a hand-written list of three (`families/_items.json`). | The program must decide whether a task needs a rule. Free text cannot be matched. | A new kind of item is a manual addition, like a new family. |
| D4 | Families name their work by tool (`create_calendar_event`), not by catalog function id. | The stage 1 agent renamed two functions in its second run and every family broke. | — |
| D5 | The only hard reading limit is 100,000 characters for one result. The total a task makes the solver read is recorded, not capped. | The trial runner's context is configured at 1,000,000; a cap of mine would be arbitrary. | The discovery paths of the calendar tasks read about 200,000 characters. |
| D6 | Failure attribution has three classes by precedents seen (none, few, three or more) and a flag for a cut-off result. | My first version had "looked but did not find" for any call of the right tool. A trace showed that this is wrong: listing the target day's calendar is no search for precedents. | It cannot tell "did not think to look" from "looked in the wrong place". |
| D7 | After a skill changed, I resumed the stage agent with a message instead of running the stage again from nothing (stage 2 once, worlds once each, three tasks). | Cheaper, and the agent applies the changed skill text. | Those outputs were not produced by one clean pass of the final skills. |
| D8 | I edited two stage outputs by hand: the field `teams: ["Product"]` on the channel rule, and its value "general channel" → "announcements channel" (C2). | Both were needed to go on; both are in git. | Two rule edits not made by the stage agent. |
| D9 | The sampling seed and the teams were chosen: I looked at three seeds and took the one that covered the three kinds of rule and the reschedule family (`--seed 2 --teams Product,Engineering`). | To exercise as much of the pipeline as possible in 12 tasks. | Not a random sample of what the sampler produces. |
| D10 | `workflows/pipeline.js` was deleted. | It was never run and no longer matched the programs. | Batch orchestration is still by hand. |
| D11 | Conditional conventions are only used with the condition met. | A task where the condition is not met is passed by the careless solution, which the acceptance forbids. | "Do not over-apply" is not tested. |

## 6. For your decision

**F1. Calendar reading, again.** We decided not to add a calendar search tool and to
record reading cost instead. The trial trace is evidence against that: the natural
query ("the last six weeks") is cut off, and because the list is oldest first, what is
cut is exactly the recent weeks where the precedents are. A solver must know to ask
week by week. Also the margin is thin: a week of w01b is 94,000 to 99,000 characters,
and w02's weeks exceed the limit, so their precedents are read day by day. Options: (a)
keep it, as a skill to learn (react to the truncation notice by narrowing); (b) add a
search tool or newest-first order to the environment; (c) keep the calendar small by
having worlds add fewer and smaller meetings. I would try (c) first and measure, and
take (b) if calendar conventions stay unreachable for strong models.

**F2. A lead to evidence in another application.** The discovery check proves that
every argument of the path comes from the request or an earlier result. It does not
prove that anything gives the solver a reason to make the call. For the channel
convention the path is "list teams, list channels, read the meetings channel", and
nothing in the request or in past meetings points there; no attempt went there (0 of
5). Either such a task is hard and fair (an assistant should check where the team
talks), or the world must leave a pointer (the past meetings' descriptions say
"announced in #meetings"). This is a design choice about what the tasks teach.

**F3. The business goal can be undecidable for the solver.** w01a-t2 asks to send a
mail "to the team". The rubric wants at least 8 members of the Engineering team and
nobody else. Past mails went to changing subsets of 6; Deborah has no access to the
Engineering team's roster; the contacts have a department field. Sonnet sent to the 25
contacts of the department and failed the core; Haiku refused to guess. The acceptance
cannot see this: the reference knows the list. The solver's-view check covers the
conventions only. It should cover the core as well: every fact the core grades must be
on the discovery path.

**F4. Rule and family can clash in meaning.** The sampler matches them by tool and kind
of item only. "A confirmation mail after scheduling" has `applies_when`: the request
asks for no mail; the family "schedule and announce" asks for a mail. The task agent
made it work and flagged it. And the kind of item "announcement mail" has no rule, so
"schedule and announce" in w02 grades the same three conventions as "schedule from a
request". The sampler needs either a check of `applies_when` by an agent, or families
that do not overlap.

**F5. Values that are not real objects.** w02a's "team mailing list in cc" is an
address that belongs to nobody (the tools accept it). The stage 2 skill now forbids
such values, but the rule `routine_mail_cc_lead` still has it; the library should be
written again before the next run.

**F6. "k controls difficulty" is still not measured**, and this run cannot measure it:
two attempts per cell at most, a solver that is not isolated, and k tied to the family
inside a world (D2). What the run does show: the main failure is not looking, at every k.

**F7. Hint.** Half the tasks say "as usual". With these numbers nothing can be said
about its effect.

**F8. Rubric strictness** is as in run v1: exact attendees, keyword checks on mail
bodies. Not reviewed again.

**F9. Traces.** The instance folder with the solver's calls is deleted when the
instance stops. I added the trace to `finish` only after the first twelve attempts, so
only the last two attempts have one (`runs/v2/tasks/<t>/trials/`).

**F10. Small things left as they are.** Four tasks of the `a` worlds were written
before the named-id rule and still have the request mail's numeric id in their
discovery path (it works; it breaks if the world's mail count changes). Three stage
agents kept sending the same final report; I stopped them after their work was done.

**F11. Cost of run v2**, in subagent tokens, roughly: stage 1, 280,000 (3 agents);
stage 2, 80,000; stage 4, 380,000 (4 worlds, with the revisions); stage 5, 900,000 (12
tasks, with the revisions); trials, 700,000 (14 attempts). About 2.3 million for 12
accepted tasks, of which the six twins cost about a third less than the first of each
pair. A task agent takes 5 to 15 minutes, most of it waiting for the acceptance run.

**Not built:** batch orchestration; the isolated trial runner; tasks where a convention
must not be applied (condition not met, item not of the kind); stage 1 for `contacts`,
`todo`, `drive`; a yield funnel over a larger batch.

## 7. Run v1 (2026-12-01), in short

The first build produced 8 rules (all of the kind "a field has a value"), one pair of
twin worlds and 6 accepted tasks (`runs/v1/`). Its problems led to design v0.5:

- Company-wide conventions were made true by rewriting whole tables (every mail of
  high importance), because a rule did not say which items it is about.
- Precedents were spread over three months and probes listed all of it at once
  (683,000 characters); a solving model cannot read that.
- k counted the graded conventions, not the conventions that apply.
- Three bugs of mine in the programs were worked around by stage agents instead of
  reported. Since then every dispatch says "do not work around a program; stop and
  report", and the final acceptance is run by the orchestrator. In run v2 agents
  stopped and reported four times (C2, C3, C4, C6) and worked around nothing.
