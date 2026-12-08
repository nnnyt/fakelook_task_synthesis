# Running the pipeline

Whoever starts the stages (a person, a script, an agent) follows this page. It is not a
stage: it does no stage's work. Every step is one command or one line to a fresh agent,
and the steps meet only in the files of `runs/<run>/`.

## Two rules

1. **Never edit what a stage produced.** Not a catalog, not a recipe, not a rule, not a
   task. Whoever gets this pipeline runs it as it is; a result that needed a hand is a
   result the pipeline cannot produce.
2. **When an output is not good enough, the stage is not good enough.** Find what the
   stage's skill or program failed to say or check, change that, take the output out of
   the run folder (a fresh agent that finds the old attempt repairs it and does not
   start again), and run the stage again from nothing with a fresh agent. Do not resume
   the old agent with a correction.

Do not take an agent's word that a check passed: look at what the checking program
wrote. For a task that is `accept.json`: only `synth.accept` writes it, with a hash of
the task's files, and the later steps take a task only when it says accepted and the
files did not change since.

An agent that cannot do what its skill asks writes a `reject.json` with a reason and
stops. That is a normal result, counted in the report.

## The steps

Every agent gets exactly one line, and is a fresh agent:
`Read stages/<n>-....md and follow it with <arguments>.`

Steps 1 and 2 describe the environment and are done once: their results do not change
with what is sampled later. A generation run starts at step 3.

| Step | Who | Line or command | Done when |
| --- | --- | --- | --- |
| 1 Explore | one agent per area, in parallel | `Read stages/1-explore-env.md and follow it with area=<area> name=explore-<area>.` | `python3 -m synth.catalog check` passed in the agent's run; then run `python3 -m synth.catalog merge` |
| 2 Propose rules | one agent per area, in parallel | `Read stages/2-propose-rules.md and follow it with area=<area> set=<set> n=<number>.` | `python3 -m synth.rules check --set <set>`: 0 problems |
| 3 Sample | a program | `python3 -m synth.sample start --run <name> --rules <set>`, then `python3 -m synth.sample tasks --n <n> --k <lo>-<hi> --seed <s>` with the options that narrow the draw | task specs are written |
| 4 Write task | one agent per task, in parallel | `Read stages/4-write-task.md and follow it with task=<task>.` | the task has `accept.json` or `reject.json` |
| 5 Accept | a program, run by the agent of step 4 as its last step | `python3 -m synth.accept --task <task>` | `accept.json` says accepted, and `python3 -m synth.sample status` shows the task as `ACCEPTED` (it does not when a file changed after the run) |
| 6 Try | a program and a solving model | `python3 -m synth.trial start --task <task> --name try-<task>` prints the prompt; give it to a fresh agent of the representative model (the attempt is evidence, not a filter); then `python3 -m synth.trial finish --task <task> --name try-<task> --label <model> --report "<its last message>"` | the task has a record in `trials/` |
| 7 Review | one agent per task, in parallel | `Read stages/7-review-task.md and follow it with task=<task>.` | the task has `review.json` |

| 8 Export | a program | `python3 -m synth.harbor --kept` | every kept task is a Harbor task in `harbor/` |

A task leaves the pipeline when step 5 accepted it and step 7 says
`keep`; step 8 writes it in the Harbor format. `python3 -m synth.sample status` prints where each task stands.

### Steps 4 to 7 as one batch

`workflows/run_batch.js` is a Claude Code workflow that runs steps 4 to 7 for every
unfinished task of the current run, a fixed number at a time (`width`, 10 by default):
when one task ends, the next one starts. It first runs `python3 -m synth.sample clear`
(the files of a writer that was interrupted are taken out of the run folder) and
`python3 -m synth.sample pending` (the next step of each task), so it can be stopped,
or stop at a usage limit, and be started again: it goes on from what is on disk. Its
arguments: `tasks` (a range such as `t001-t050`), `width`, `author` (the model that
writes and reviews), `solver` (the model that tries), `runner` (a small model that only
runs the programs between the agent steps). A task that is rejected is not written
again.

`python3 -m synth.sample --help` lists what narrows the draw: areas, kinds of rule,
single rules, teams, how many conventions a task needs (k), how often the request says
"as usual". A user who wants only some kinds of task sets these; nothing else changes.

## Which models

The pipeline does not depend on a model: every agent stage is a skill file and one
launch line. What was used while it was built:

| Stage | Model |
| --- | --- |
| 1 Explore, 2 Propose rules | Claude Fable 5.2 (`claude-fable-5-2`), as sub-agents of a Claude Code session |
| 4 Write task, 7 Review | Claude Fable 5.2 while the pipeline was built and for the first part of run `final`; Claude Opus 5.5 (`claude-opus-5-5`) for the rest of it. `runs/final/report.md` says which task had which |
| 6 Try | Claude Haiku 5.5 (`claude-haiku-5-5`), one attempt per task |

The solving model of stage 6 is deliberately a smaller one than the authors: its attempt
is evidence for the review, not a filter. It ran on the same machine as the task files
and was only told to use the tool command, so those attempts are not an isolated
evaluation. For reported results, run the target model in a container that sees only the
MCP address.

## What to record

In `runs/<run>/report.md`: for each stage how many agents ran, how many outputs passed
at once, were rejected with which reason, or were dropped; every skill or program
changed during the run, why, and which stages ran again because of it.
