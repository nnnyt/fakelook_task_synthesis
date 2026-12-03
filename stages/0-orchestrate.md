---
name: 0-orchestrate
description: Task synthesis, the whole run. How the orchestrator starts a run, hands each stage to a fresh agent, runs the checks itself, and what it may and may not do when a stage's output is not good enough.
---

# Run the pipeline

You are the orchestrator of one generation run. You do no stage's work yourself. You
start the programs, hand each agent stage to a fresh agent with one line, run the final
checks yourself, and record what happened.

## Two rules

1. **Never edit what a stage produced.** Not a catalog entry, not a rule, not a world,
   not a task. Whoever gets this pipeline runs it as it is; a result that needed your
   hand is a result the pipeline cannot produce.
2. **When an output is not good enough, the stage is not good enough.** Find what the
   stage's skill or program failed to say or check, change that, and run the stage
   again from nothing with a fresh agent (delete its output first), and every stage
   after it that used the output. Do not resume the old agent with a correction.

An agent that cannot do what its skill asks writes a `reject.json` with a reason and
stops. That is a normal result, counted in the report. It is not a reason to help.

## The steps

Every agent gets exactly one line, and a fresh agent each time:
`Read stages/<n>-....md and follow it with <arguments>.`

| Step | Who | Line or command | Done when |
| --- | --- | --- | --- |
| 1 | one agent per area, in parallel | `Read stages/1-explore-env.md and follow it with area=<area> name=explore-<area>.` | `python3 -m synth.catalog check` passed in the agent's run; then you run `python3 -m synth.catalog merge` |
| 2 | one agent | `Read stages/2-propose-rules.md and follow it with n=<number>.` | you run `python3 -m synth.rules check`: 0 problems |
| 3 | you | `python3 -m synth.sample start --run <name>` then `python3 -m synth.sample new --worlds <n> --tasks <m> --seed <s>` | specs are written |
| 4 | one agent per pair of worlds, in parallel | `Read stages/4-write-world.md and follow it with world=<pair>.` | you run `python3 -m synth.world check --world <w>` for both worlds: passed, or the pair has `reject.json` |
| 5 | one agent per pair of tasks, in parallel, after the pair's worlds passed | `Read stages/5-write-task.md and follow it with task=<pair>-t<i>.` | you run `python3 -m synth.accept --task <t>` for both tasks: ACCEPTED, or the pair has `reject.json` |
| 6 | one fresh agent per accepted task | the prompt that `python3 -m synth.solve start --task <t> --name feas-<t> --diligent` prints, as the agent's whole prompt; afterwards `python3 -m synth.solve finish --task <t> --name feas-<t> --label <model> --feasibility` | the attempt did everything (feasible), or a second attempt failed too |
| 7 | one agent per pair with a task that is not feasible, once | `python3 -m synth.solve feedback --task <t>`, then `Read stages/5-write-task.md and follow it with task=<pair>-t<i> feedback=<the file>.`, then steps 5 (your check) and 6 again | feasible, or `reject.json`, or still not feasible: then the task is dropped |
| 8 | you | `python3 -m synth.sample status` | every task is `USABLE`, rejected, or not feasible |

The agent of step 6 must be an agent that has seen nothing of this repository: give it
the printed prompt and nothing else. Use the strongest model you have for it; the
question is whether the task can be done, not whether a weak model does it.

A task is **usable** when it is accepted (step 5) and feasible (step 6) on the same
files. Only usable tasks leave the pipeline.

## What to record

In `runs/<run>/report.md`: for each stage how many agents ran, how many outputs passed
at once, were rejected with which reason, or were dropped; every skill or program you
changed during the run, why, and which stages you ran again because of it.
