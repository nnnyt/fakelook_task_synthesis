# kimi_interview_task_synthesis

A pipeline that turns an office environment (Fakelook: mail, calendar, contacts, to-do,
team channels, drive) into RL training tasks about **implicit conventions**: the user
states a business goal, and the way the company does such things is visible only in the
environment's history.

The design is in [docs/DESIGN.md](docs/DESIGN.md) (Chinese); section 9 lists the design
points that need review.

## How the pipeline runs

Each agent stage is a skill: a file in `stages/` that a fresh agent reads and follows.
The agent works through a few command-line programs in `synth/`, and the stage ends
with a program that checks its output. Nothing in the pipeline is a hand-written list of
task types, item types or conventions: what the environment can do comes from stage 1,
the conventions from stage 2, the situations from stage 6.

| Step | Who | Skill or program | Output |
| --- | --- | --- | --- |
| 1 Explore the environment | agent, one per area | `stages/1-explore-env.md` | `envs/fakelook/catalog/<area>.json`, `envs/fakelook/recipes/<area>.py` |
| 2 Propose conventions | agent, one per area | `stages/2-propose-rules.md` | `rules/<set>/<rule>.json` |
| 3 Sample worlds | program | `python3 -m synth.sample worlds` | `runs/<run>/worlds/<w>/world.json` |
| 4 Write a world | agent, one per world | `stages/4-write-world.md` | `patch.py`, `evidence.json` |
| 5 Plan tasks | program | `python3 -m synth.sample tasks` | `runs/<run>/tasks/<t>/spec.json` |
| 6 Write a task | agent, one per task | `stages/6-write-task.md` | `instruction.md`, `setup.py`, `verify.py`, `solutions.json`, `notes.md` |
| 7 Accept | program | `python3 -m synth.accept --task <t>` | `accept.json` |

Steps 1 and 2 describe the environment and are done once. A generation run starts at
step 3; its options (`python3 -m synth.sample --help`) decide which areas, kinds of
rule, teams and difficulty (k, the number of conventions a task needs) are drawn.

`stages/0-orchestrate.md` is how a run is driven. To give a stage to an agent:

```
Read stages/4-write-world.md and follow it with world=w03.
```

`python3 docs/build_page.py` builds one page with every stage, its inputs and outputs,
and the full text of every skill and program.

## Where things are

| Path | What |
| --- | --- |
| `ENVIRONMENT.md` | how to work with the environment; every stage agent reads it first |
| `envs/fakelook/` | what stage 1 found: `catalog/`, `catalog.md`, `recipes/` |
| `rules/<set>/` | rule sets, by version |
| `runs/<run>/` | one generation run: `worlds/`, `tasks/`, `run.json`, `report.md`; `runs/CURRENT` names the run the programs work on |
| `archive/pipeline-v3/` | the outputs of the earlier pipeline (families, twin worlds, rubric files); not used by the programs |
| `docs/BUILD_LOG.md` | what each build showed and what was changed because of it |

## Programs

| Command | What it does |
| --- | --- |
| `python3 -m synth.env up/down/list` | start and stop isolated instances; `--seed` starts one from a built world |
| `python3 -m synth.mcp tools/show/call` | the tools of an instance; `call --diff` prints the database rows a call changed |
| `python3 -m synth.catalog check/merge` | check one area's catalog and try its recipes on a real instance; merge all areas into `catalog.md` |
| `python3 -m synth.rules check/list --set <set>` | check a rule set against the catalog |
| `python3 -m synth.sample start/worlds/tasks/status` | start a run; draw worlds; plan tasks for written worlds; show progress |
| `python3 -m synth.world recipes/build/check` | list the recipes; apply a world's patch to the base database; run its evidence probes through the tools |
| `python3 -m synth.grade` | grade one attempt from two database snapshots with the task's `verify.py` |
| `python3 -m synth.accept --task <t>` | decide whether a written task is usable, without a solving model |
| `python3 -m synth.trial start/tool/finish` | let a model try a task and grade it; a measurement, not a stage |

## Requirements

Python 3 (standard library only), rootless podman, and the delivered Fakelook package
(images and source). The package is not in this repository; set `FAKELOOK_PACKAGE` to
its folder (see `synth/config.py`).
