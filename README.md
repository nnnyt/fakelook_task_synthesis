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

| Stage | Who | Skill or program | Output |
| --- | --- | --- | --- |
| 1. Explore the environment | agent, one per area | `stages/1-explore-env.md` | `envs/fakelook/catalog/<area>.json` |
| 2. Propose conventions | agent | `stages/2-propose-rules.md` | `rules/<id>.json` |
| 3. Sample worlds and task specs | program | `python3 -m synth.sample new` | `runs/<run>/worlds/<w>/world.json`, `runs/<run>/tasks/<t>/spec.json` |
| 4. Write a world | agent, one per world | `stages/4-write-world.md` | `runs/<run>/worlds/<w>/patch.py`, `evidence.json` |
| 5. Write a task | agent, one per task | `stages/5-write-task.md` | `runs/<run>/tasks/<t>/setup.py`, `instruction.md`, `rubric.json`, `solutions.json` |
| 6. Feasibility attempt | a fresh agent that is told to look | `python3 -m synth.solve start --diligent` | `runs/<run>/tasks/<t>/trials.jsonl`, `trials/` |

Every agent stage ends with a program that checks its output (`synth.catalog check`,
`synth.rules check`, `synth.world check`, `synth.accept`). `python3 -m synth.sample status`
shows where every world and task stands.

What one generation run produces is in `runs/<run>/`; `runs/CURRENT` names the run the
programs work on. Run `v3` is the current one: 12 rules (value, process and conditional
conventions), two pairs of twin worlds and 16 tasks, all accepted and all done in full
by a fresh agent in the feasibility attempt ([runs/v3/report.md](runs/v3/report.md)).
Runs `v1` and `v2` are the earlier builds; [docs/BUILD_LOG.md](docs/BUILD_LOG.md) says
what each showed and what was changed because of it.

`stages/0-orchestrate.md` is how a run is driven. `python3 docs/build_page.py` builds
one page with every stage, its inputs and outputs, and the full text of every skill
and program.

To give a stage to an agent:

```
Read stages/1-explore-env.md and follow it with area=calendar name=explore-calendar.
```

## Programs

| Command | What it does |
| --- | --- |
| `python3 -m synth.env up/down/list` | start and stop isolated instances; `--seed` starts one from a built world |
| `python3 -m synth.mcp tools/show/call` | the tools of an instance; `call --diff` prints the database rows a call changed |
| `python3 -m synth.catalog check/merge` | check one area's catalog; merge all areas into `envs/fakelook/catalog.md` |
| `python3 -m synth.rules check/list` | check the rule library against the catalog |
| `python3 -m synth.sample start/new/status` | start a run; sample worlds and task specs; show progress and coverage |
| `python3 -m synth.world build/check` | apply a world's patch to the base database; run its evidence probes through the tools |
| `python3 -m synth.judge` | grade one attempt from two database snapshots and a task's rubric |
| `python3 -m synth.accept --task <t>` | decide whether a written task is usable, without a solving model: discovery path, reference, wrong variants, twin |
| `python3 -m synth.solve start/tool/finish` | let a model try a task, grade it, and say for each missed convention how many precedents the model saw |

[ENVIRONMENT.md](ENVIRONMENT.md) is the page every stage agent reads first.

## Requirements

Python 3 (standard library only), rootless podman, and the delivered Fakelook package
(images and source). The package is not in this repository; set `FAKELOOK_PACKAGE` to
its folder (see `synth/config.py`).
