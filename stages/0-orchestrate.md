---
name: 0-orchestrate
description: Task synthesis, the whole run. How the orchestrator hands each stage to a fresh agent, runs the programs and the checks itself, and what it may and may not do when a stage's output is not good enough.
---

# Run the pipeline

You are the orchestrator. You do no stage's work yourself. You start the programs, hand
each agent stage to a fresh agent with one line, run the checks yourself, and record
what happened.

## Two rules

1. **Never edit what a stage produced.** Not a catalog, not a recipe, not a rule, not a
   world, not a task. Whoever gets this pipeline runs it as it is; a result that needed
   your hand is a result the pipeline cannot produce.
2. **When an output is not good enough, the stage is not good enough.** Find what the
   stage's skill or program failed to say or check, change that, delete the output, and
   run the stage again from nothing with a fresh agent, and every stage after it that
   used the output. Do not resume the old agent with a correction.

An agent that cannot do what its skill asks writes a `reject.json` with a reason and
stops. That is a normal result, counted in the report. It is not a reason to help.

## The steps

Every agent gets exactly one line, and is a fresh agent:
`Read stages/<n>-....md and follow it with <arguments>.`

Steps 1 and 2 describe the environment and are done once: their results do not change
with what is sampled later. A generation run starts at step 3.

| Step | Who | Line or command | Done when |
| --- | --- | --- | --- |
| 1 Explore | one agent per area, in parallel | `Read stages/1-explore-env.md and follow it with area=<area> name=explore-<area>.` | `python3 -m synth.catalog check` passed in the agent's run; then you run `python3 -m synth.catalog merge` |
| 2 Propose rules | one agent per area, in parallel | `Read stages/2-propose-rules.md and follow it with area=<area> set=<set> n=<number>.` | you run `python3 -m synth.rules check --set <set>`: 0 problems |
| 3 Sample worlds | you | `python3 -m synth.sample start --run <name> --rules <set>`, then `python3 -m synth.sample worlds --n <n> --seed <s>` with the options that narrow the draw | world specs are written |
| 4 Write world | one agent per world, in parallel | `Read stages/4-write-world.md and follow it with world=<world>.` | you run `python3 -m synth.world check --world <world>`: passed, or the world has `reject.json` |
| 5 Plan tasks | you | `python3 -m synth.sample tasks --per-world <m> --seed <s>` | task specs are written for every checked world |
| 6 Write task | one agent per task, in parallel | `Read stages/6-write-task.md and follow it with task=<task>.` | the task has `accept.json` or `reject.json` |
| 7 Accept | you | `python3 -m synth.accept --task <task>` for every written task, then `python3 -m synth.sample status` | every task is `ACCEPTED`, not accepted, or rejected by its writer |

Only tasks that your own run of step 7 accepts leave the pipeline.

`python3 -m synth.sample --help` lists what narrows the draw: areas, kinds of rule,
single rules, teams, how many conventions a world has, how many conventions a task
needs (k). A user who wants only some kinds of task sets these; nothing else changes.

## What to record

In `runs/<run>/report.md`: for each stage how many agents ran, how many outputs passed
at once, were rejected with which reason, or were dropped; every skill or program you
changed during the run, why, and which stages you ran again because of it.
