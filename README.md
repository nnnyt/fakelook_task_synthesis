# kimi_interview_task_synthesis

A pipeline that turns an office environment (Fakelook: mail, calendar, contacts, to-do,
team channels, drive) into RL training tasks about **implicit company conventions**: the
user states a business goal, and the way the company does such things is only visible in
the environment's history.

The design is in [docs/DESIGN.md](docs/DESIGN.md).

## How the pipeline runs

Each stage is an agent skill: a file in `stages/` that a fresh agent reads and follows.
The agent works through a few command-line programs in `synth/`, and the stage ends with
a program that checks the agent's output.

| Stage | Skill | Output | State |
| --- | --- | --- | --- |
| 1. Explore the environment | `stages/1-explore-env.md` | `envs/fakelook/catalog/<area>.json` | first run |
| 2. Propose conventions | — | rule library | not written |
| 3. Sample worlds and task specs | — (a program) | task specs | not written |
| 4. Write a task (evidence, instruction, verifier) | — | one task folder | not written |
| 5. Accept or reject | — | accepted tasks, reject reasons | not written |

To give a stage to an agent:

```
Read stages/1-explore-env.md and follow it with area=calendar name=explore-calendar.
```

## Programs

| Command | What it does |
| --- | --- |
| `python3 -m synth.env up/down/list` | start and stop isolated instances; `--seed` starts one from a modified database |
| `python3 -m synth.mcp tools/show/call` | the tools of an instance; `call --diff` prints the database rows a call changed |
| `python3 -m synth.dbdiff a b` | row-level difference of two database snapshots |
| `python3 -m synth.catalog check/merge` | check one area's catalog; merge all areas into `envs/fakelook/catalog.md` |

[ENVIRONMENT.md](ENVIRONMENT.md) is the page every stage agent reads first.

## Requirements

Python 3 (standard library only), rootless podman, and the delivered Fakelook package
(images and source). The package is not in this repository; set `FAKELOOK_PACKAGE` to
its folder (see `synth/config.py`).
