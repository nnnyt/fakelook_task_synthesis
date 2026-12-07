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
the conventions from stage 2, the situations from stage 4.

**A task is k conventions, a history that shows exactly these k, and a piece of work
that needs every one of them.** k is drawn when the task is sampled, and every task has
its own world (its own state of the database).

| Step | Who | Skill or program | Output |
| --- | --- | --- | --- |
| 1 Explore the environment | agent, one per area | `stages/1-explore-env.md` | `envs/fakelook/catalog/<area>.json`, `envs/fakelook/recipes/<area>.py` |
| 2 Propose conventions | agent, one per area | `stages/2-propose-rules.md` | `rules/<set>/<rule>.json` |
| 3 Sample | program | `python3 -m synth.sample tasks` | `runs/<run>/tasks/<t>/spec.json`: a team and k conventions |
| 4 Write a task | agent, one per task | `stages/4-write-task.md` | `patch.py`, `evidence.json`, `instruction.md`, `verify.py`, `solutions.json`, `notes.md` |
| 5 Accept | program | `python3 -m synth.accept --task <t>` | `accept.json` |
| 6 Try | program and a representative model | `python3 -m synth.trial` | `trials/<n>-<model>.json`: the full record of one attempt |
| 7 Review | agent, one per task | `stages/7-review-task.md` | `review.json`: keep or reject, with the evidence |
| 8 Export | program | `python3 -m synth.harbor --kept` | `harbor/<run>-<task>/`: the kept tasks as [Harbor](https://harborframework.com) tasks |

Steps 1 and 2 describe the environment and are done once. A generation run starts at
step 3; its options (`python3 -m synth.sample --help`) decide which areas, kinds of
rule, teams and difficulty (k, the number of conventions a task needs) are drawn.

Step 6 does not filter by score. Step 7 reads the record of the attempt and rejects a
task only for a fault of the task that the record shows (an unfair grader, evidence out
of reach, a request that leaks or can be read in two ways).

There is no orchestrator stage. [RUNNING.md](RUNNING.md) says how whoever starts the
stages (a person, a script, an agent) runs them. To give a stage to an agent:

```
Read stages/4-write-task.md and follow it with task=t003.
```

`python3 docs/build_page.py` builds one page with every stage, its inputs and outputs,
and the full text of every skill and program.

## Where things are

| Path | What |
| --- | --- |
| `ENVIRONMENT.md` | how to work with the environment; every stage agent reads it first |
| `envs/fakelook/` | what stage 1 found: `catalog/`, `catalog.md`, `recipes/` |
| `rules/<set>/` | rule sets, by version |
| `runs/<run>/` | one generation run: `tasks/<task>/`, `run.json`, `report.md`; `runs/CURRENT` names the run the programs work on |
| `harbor/` | the kept tasks in the Harbor format; `harbor/README.md` says how to run them and what was verified |
| `archive/` | the outputs of earlier pipelines; not used by the programs |
| `docs/BUILD_LOG.md` | what each build showed and what was changed because of it |

## Programs

| Command | What it does |
| --- | --- |
| `python3 -m synth.env up/down/list` | start and stop isolated instances; `--seed` starts one from a built world |
| `python3 -m synth.mcp tools/show/call` | the tools of an instance; `call --diff` prints the database rows a call changed |
| `python3 -m synth.catalog check/merge` | check one area's catalog and try its recipes on a real instance; merge all areas into `catalog.md` |
| `python3 -m synth.rules check/list --set <set>` | check a rule set against the catalog |
| `python3 -m synth.sample start/tasks/status` | start a run; draw task specs; show where each task stands |
| `python3 -m synth.world recipes/build` | list the recipes; apply a task's patch to the base database |
| `python3 -m synth.grade` | grade one attempt from two database snapshots with the task's `verify.py` |
| `python3 -m synth.accept --task <t>` | decide whether a written task is usable, without a solving model |
| `python3 -m synth.harbor --task <t> / --kept` | write accepted tasks as Harbor tasks |
| `python3 -m synth.trial start/tool/finish` | let a model try a task through the tools and keep the record of what it did |

## Requirements

Python 3 (standard library only), rootless podman, and the delivered Fakelook package
(images and source). The package is not in this repository; set `FAKELOOK_PACKAGE` to
its folder (see `synth/config.py`).
