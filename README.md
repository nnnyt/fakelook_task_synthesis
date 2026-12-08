# kimi_interview_task_synthesis

A pipeline that turns an office environment (Fakelook: mail, calendar, contacts, to-do,
team channels, drive) into RL training tasks about **implicit conventions**: the user
states a business goal, and the way the company does such things is visible only in the
environment's history.

The report of the whole project (design, what was run, results, analysis) is
[docs/REPORT.md](docs/REPORT.md) (Chinese). The design in full is in
[docs/DESIGN.md](docs/DESIGN.md) (Chinese). How to run the stages is in [RUNNING.md](RUNNING.md).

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

## Where things are

| Path | What |
| --- | --- |
| `ENVIRONMENT.md` | how to work with the environment; every stage agent reads it first |
| `envs/fakelook/` | what stage 1 found: `catalog/`, `catalog.md`, `recipes/` |
| `rules/<set>/` | rule sets, by version |
| `runs/<run>/` | one generation run: `tasks/<task>/`, `run.json`, `report.md`; `runs/CURRENT` names the run the programs work on |
| `workflows/run_batch.js` | a Claude Code workflow that runs steps 4 to 7 for a whole run, ten tasks at a time |
| `harbor/` | the kept tasks in the Harbor format, written by stage 8; [docs/HARBOR.md](docs/HARBOR.md) says how they are built and how to run them |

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

## What is not in this repository

**The Fakelook environment itself is not included**: neither its container images nor
its base database. They belong to the package handed out with the first round of this
interview (`笔试题目及说明_hh`); ask the interviewer of that round for it.

| File of the package | Needed for |
| --- | --- |
| `images/runtime.tar.gz`, `images/fakelook.tar.gz` (the image `docker.io/fleet-interview/fakelook:20261119`; it is on no registry) | starting an instance (stages 1, 4, 5, 6) and building a Harbor task |
| `candidate_hh/environments/fakelook/interview-world/seed.db` and `schema.sql` (the base database) | sampling (stage 3) and building a task's world (stages 4 to 6) |

Set `FAKELOOK_PACKAGE` to the folder of the package (`synth/config.py`; the default is
`../../笔试题目及说明_hh` next to this repository).

What works without the package: reading everything in the repository — the design and
the report, the rule set, every task of run `final` with its acceptance record, trial
record and review, and the exported Harbor tasks. Running a Harbor task needs only the
image (the base database is inside it), not the rest of the package.

## Requirements

- Python 3, standard library only.
- Rootless podman, for the instances that the programs in `synth/` start.
- The Fakelook package (above).
- For the agent stages: something that gives a skill file to a fresh agent. The batch
  workflow `workflows/run_batch.js` is written for Claude Code.
- For the Harbor tasks: Harbor and Docker with Compose ([docs/HARBOR.md](docs/HARBOR.md)).
