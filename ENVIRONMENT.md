# The environment

Fakelook is an office application with six areas: mail, calendar, contacts, to-do lists,
team channels and chats, and a file drive. It runs in a container with its own SQLite
database. The database holds one company (124 users in 9 teams). The date inside the
application is fixed at **2025-10-14**. The logged-in user is **Deborah Hamilton**
(`deborah.hamilton@cultivacore.com`, user id 24).

The solving agent works only through the MCP tools of the application (93 tools). The
authors of rules, worlds and tasks (you) may also read the database.

This page says how to work with the environment. What the environment does (every
function, what each read tool returns, how items are stored) is not here: stage 1 found
it by experiment and wrote it to `envs/fakelook/catalog.md`.

Run every command from the root of this repository.

## Instances

An instance is one running copy of the application. Each one has its own database, so
what you change in one instance does not reach another.

```bash
python3 -m synth.env up --name <instance>      # start; prints the path of its database
python3 -m synth.env down --name <instance>    # stop and delete
python3 -m synth.env list
```

Starting takes about 10 seconds. Other agents work on the same machine: `list` shows
their instances too. Start instances only under names that begin with the id you were
given (your area, world or task), and stop only those.

## Tools

```bash
python3 -m synth.mcp tools --name <instance> --area <area>           # one line per tool: name(parameters)
python3 -m synth.mcp show  --name <instance> <tool>                  # full description and schema
python3 -m synth.mcp call  --name <instance> <tool> '{"name": "value"}'
python3 -m synth.mcp call  --name <instance> <tool> '{...}' --diff
```

- The areas are `mail`, `calendar`, `contacts`, `todo`, `teams`, `drive`.
- In the tool list, `name?` is an optional parameter, and `=value` is the default that
  the tool declares.
- `call` prints `OK` or `TOOL ERROR` with the size of the result (`[65,801 characters,
  12 items]`), then the text that the tool returned. Long text is cut on your screen;
  `--max <chars>` shows more. The size is always that of the whole result.
- `call --diff` also prints the database rows that the call inserted (`+`), updated
  (`~`) or deleted (`-`). A long value in a diff line is cut at 160 characters; read the
  database when you need all of it.
- **A solving agent sees at most 100,000 characters of one tool result.** The rest is
  cut off. Every check of this pipeline that reads through the tools cuts at the same
  place.

## The database

`env up` prints two paths: `db` is the database as it is now, and `baseline` is a copy
taken when the instance started. Read them with `sqlite3 -readonly <path> "<query>"`;
`sqlite3 -readonly <path> ".schema <table>"` prints the columns of a table. To learn
what the company's data looks like, read `baseline`: it has none of your own changes.
Never write to the database of a running instance.

## Runs and rule sets

- A **rule set** is a folder `rules/<set>/`, one file per rule. Sets are versions; a set
  is not changed after a run used it.
- Everything that one generation run produces is in `runs/<run>/`: `worlds/`, `tasks/`
  and `run.json` (the rule set, the sampling commands). The current run is named in
  `runs/CURRENT`; every program works on it. `python3 -m synth.sample status` prints
  where each world and task stands.

## Worlds

A **world** is the base database plus a history that shows a set of conventions. It is
written as a patch, `runs/<run>/worlds/<world>/patch.py`, with one function `apply(w)`.
The patch runs on a copy of the base database before an instance starts. A task may add
`runs/<run>/tasks/<task>/setup.py` with the same `apply(w)`; it runs after the world's
patch.

`w` has general methods for rows:

| Method | What it does |
| --- | --- |
| `w.q(sql, *params)` | the rows of a query, as dicts |
| `w.one(sql, *params)` | the single row of a query; fails when there are none or several |
| `w.insert(table, like=None, **columns)` | a new row; with `like` (the id of an existing row) a copy of that row with `columns` changed. Returns the new id |
| `w.update(table, where, params=(), **columns)` | change columns of existing rows; fails when no row matches |
| `w.delete(table, where, params=())` | delete rows |
| `w.run(sql, *params)` | any other statement |
| `w.shift(time, minutes=0, days=0)`, `w.iso(time)` | a time moved; a time in the form the database uses (`2025-09-30T14:05:00Z`) |
| `w.today`, `w.me` | the application's date; the logged-in user as `{id, email, name}` |

and the **recipes** of each area: `w.<area>.<recipe>(...)`. A recipe writes one past item
(a meeting, a mail, a channel message) the way the application stores it, so that the
tools show it. Stage 1 wrote the recipes and tested each one on a real instance.

```bash
python3 -m synth.world recipes [--area <area>]     # every recipe with its arguments and what it does
```

Use a recipe when one exists for the item; use the general methods for everything else.
A patch must give the same result every time it runs: no random numbers, no current
time. Times are UTC.

```bash
python3 -m synth.world build --world <world> [--task <task>]     # run the patches; prints what they did; the last line is the path of the result
python3 -m synth.env up --name <instance> --seed <that path>     # start an instance from it (the built file is moved into the instance; build again for another instance)
python3 -m synth.world check --world <world>                     # build, start, run the probes of evidence.json through the tools, stop
```

## Grading

A task is graded from two snapshots of the database: `before` (the instance's baseline)
and `after`. The grader of a task is code, `runs/<run>/tasks/<task>/verify.py`.
`python3 -m synth.grade --help` describes what it gets and what it returns.

`python3 -m synth.accept --task <task>` runs a task's solutions through the tools on
fresh instances and grades them. It takes two to five minutes, and three times that
when other agents use the machine: run it in the background and wait for it; do not
put a time limit on it.
