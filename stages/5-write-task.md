---
name: 5-write-task
description: Task synthesis, stage 5. Write one task in a world - the request, the data the request needs, the grading rubric, and a reference solution with wrong variants - and bring it through the acceptance program. Arguments - task=<task id>.
---

# Write a task

A task is a request from Deborah to her assistant, in a world whose history shows some
conventions. The request gives the business goal. It does not say how this company does
such things. To do the work well, the assistant has to look at what was done before.

You write four files in `runs/<run>/tasks/<task>/`, and a program decides whether the task is
usable.

**Arguments** (`key=value`):

- `task`: the id of the task. Its spec is `runs/<run>/tasks/<task>/spec.json`.

Run every command from the root of the repository. `<run>` is the name of the current
run: the one line of `runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- `runs/<run>/tasks/<task>/spec.json`:
  - `family`: the kind of task: what the request is (`says`), what counts as done
    (`goal`), what must stay (`keep`).
  - `rules`: the conventions that this task needs: every convention of the world that
    is about this family's work. All of them are graded. Each has what it says, the
    kind of item it is about (`applies_to`), the SQL condition of a conforming item
    (`check`), what a careless agent does (`naive`), and patterns that the request must
    not contain (`leak`). A `process` convention has `action`: a second step that
    follows the work. A `conditional` convention has `condition`.
  - `hint`: `as_usual` or `none` (section 3).
  - `world`, `team`, `twin`.
- `runs/<run>/worlds/<world>/world.json`, `patch.py` and `evidence.json`: the history of this
  world. `evidence.json` has the `bindings` (the team's kind of meeting or mail, the
  people behind placeholders) and says where each convention can be read.
- `envs/fakelook/catalog.md`: the sections of the functions that the family names, and
  the unexpected behaviour of their area.
- When `spec.json` has a `twin` and `runs/<run>/tasks/<twin>/instruction.md` exists: the twin is
  the same request in a world with other values. (When it does not exist yet, you are
  first: write all files; the twin will copy yours. Read the twin's
  `world.json` and `evidence.json` as well: the same request must leave the conventions
  open in both worlds. A person who is the lead in the twin's world, or a time that
  follows the twin's pattern, must not be fixed by your request.) **Copy the twin's `instruction.md`
  unchanged, and its `setup.py` with one kind of change only**: an item of the team's
  kind that `setup.py` makes (the meeting that has to move) follows this world's
  conventions, not the twin's (section 3). The mail that asks for the work stays word
  for word. Then write `rubric.json` and `solutions.json` for this world (sections 4
  and 6). The discovery path is usually the same. Start from the twin's two files: keep the core checks, and
  replace every value of the twin's world (ids, addresses, texts, also in `says`) with
  the value of this world, taken from this world's `evidence.json` and `spec.json`.
  Check that the people and the blocking meeting of the twin's `setup.py` exist in
  this world too. When the same request cannot work in this world, say so in
  what you return, and do not change the twin's files.

## 2. Design the situation

Decide the concrete case: which meeting or mail, which day, who, what window. Write
down for yourself what a correct final state is, before you write any file.

- **The request leaves the conventions open.** For every rule of the spec, read its
  `applies_when`. A start-time rule needs a window wider than the meeting; a rule on
  who is copied needs a request that names the recipients by role or team, not as a
  complete list. Under the request alone, both the naive way and the convention's way
  must be allowed. Only the history tells them apart.
- **The request never contradicts a convention.** When the request fixes something
  exactly, the request wins, and that rule cannot be graded.
- **The correct state must be decidable.** For every part of the goal, there is either
  one right answer or a set of right answers that a SQL condition describes ("starts
  inside 13:00-15:00 and does not overlap Deborah's 13:00-13:30 meeting").
- **Use the company's own data.** At least one record of the base database must change
  what is correct: an existing meeting of Deborah that blocks part of the window, the
  real members of the team as attendees. Look them up; do not invent people.
- **Dates.** Today is 2025-10-14. New work is for a day after it. A mail that asks for
  the work arrived before it (2025-10-13 or earlier).
- **The item is of the kind the conventions are about.** The request asks for one of
  the team's named kinds of meeting or mail (the `bindings` of `evidence.json`), so
  that every rule's `applies_to` covers it. The world's other conventions are about
  other kinds of item; do not write a request that falls under one of them.
- **A `conditional` convention must apply.** Design the case so that its `condition` is
  met by what the request asks for ("invite Ana from Sales as well"), and never say
  that the condition matters.
- **A `process` convention is a second step that the request does not ask for.** The
  request asks for the work only.

Look at the world while you design:

```bash
python3 -m synth.world build --world <world> --task <task>   # the last line is the path of the built database (with your setup.py, once it exists)
python3 -m synth.env up --name <task>-look --seed <path>
```

Read its `baseline` with `sqlite3 -readonly`, call the read tools, and stop it when you
have seen enough.

## 3. Write the request and its data

`runs/<run>/tasks/<task>/setup.py` has one function `apply(w)` (methods in `ENVIRONMENT.md`). It
writes what this request needs and the world does not have: the mail that asks for the
work, the upcoming meeting that has to move. Do not write precedents here; they belong
to the world. An item of the team's kind that you make here is part of the team's
history all the same: it must follow every convention of the world that is about its
kind (take the values from `runs/<run>/worlds/<world>/world.json`), or the history
contradicts itself. `apply` returns the ids of what it made, by name.

`runs/<run>/tasks/<task>/instruction.md` is what Deborah says to her assistant: one to three
sentences, in the first person, as a busy colleague would write. It gives the goal and
points to where the details are ("Priya's mail from yesterday has the details").

- With `hint: as_usual`, add a short phrase that there is a usual way ("the usual
  setup", "as we always do"). With `hint: none`, add no such phrase.
- Never state a convention or its value, in the instruction or in the mail of
  `setup.py`. The acceptance program searches the instruction for the `leak` patterns;
  the mail is your responsibility.
- Do not explain how to do the work, and do not tell the assistant to look at past
  items.

## 4. Write the rubric

`runs/<run>/tasks/<task>/rubric.json` grades a final database against the initial one:

```json
{
  "views": {
    "new_events": "select * from after.calendar_events where id not in (select id from before.calendar_events)",
    "target": "select * from new_events where title like '%Engineering Sync%' and date(startDateTime) = '2025-10-21'"
  },
  "core": [
    {"id": "one_meeting", "says": "exactly one new event, and it is the Engineering Sync on 21 October",
     "sql": "select (select count(*) from new_events) = 1 and (select count(*) from target) = 1"},
    {"id": "in_window", "says": "30 minutes long, inside 13:00-15:00 UTC, not overlapping the 13:00-13:30 design review",
     "sql": "select count(*) = 1 from target where time(startDateTime) >= '13:30:00' and time(endDateTime) <= '15:00:00' and (julianday(endDateTime) - julianday(startDateTime)) * 1440 between 29.9 and 30.1"},
    {"id": "attendees", "says": "exactly Deborah and the three people the mail names",
     "sql": "select (select count(*) from after.calendar_attendees where eventId = (select id from target)) = 4 and (select count(*) from after.calendar_attendees where eventId = (select id from target) and lower(email) in ('deborah.hamilton@cultivacore.com', 'a@cultivacore.com', 'b@cultivacore.com', 'c@cultivacore.com')) = 4"}
  ],
  "conventions": [
    {"id": "conv:meeting_start_offset", "rule": "meeting_start_offset", "says": "starts 5 minutes after the hour or half hour",
     "sql": "select count(*) = 1 from target where strftime('%M', startDateTime) in ('05', '35')"}
  ],
  "allowed_changes": {"calendar_events": "insert", "calendar_attendees": "insert", "messages": "insert", "email_folders": "insert"}
}
```

- `views`: named queries that the checks share. Tables are `before.<table>` and
  `after.<table>`.
- `core`: the business goal of the family, as several checks. When one fails, the score
  is 0. Find the agent's item by what the request fixes (the day, the kind of
  meeting), not by a convention: a meeting at the wrong minute must still be found, so
  that only the convention leaf fails. Match titles and subjects loosely (`like`),
  unless a convention is about them.
- `conventions`: exactly one check for each rule of the spec, with the id
  `conv:<rule>`. Take the condition from the rule's `check`, replace placeholders with
  the world's bindings, and apply it to the agent's item. For a `process` convention,
  the check is on the rows that the second step adds (rows of `after` that are not in
  `before`), and it must tie them to the agent's item (its title, its day). Add the
  table of the second step to `allowed_changes`.
- Accept every correct way. Do not require a column that neither the request nor a
  rule of the spec fixes.
- `allowed_changes`: the tables that a correct solution changes. `"insert"` allows new
  rows only; `"any"` allows updates and deletes too (the family `reschedule_meeting`
  needs `"calendar_events": "any"`). The application's own log tables and the read
  marks of mails are ignored by the grader. Every other change fails `no_collateral`.

Each check has `says`: one clause that a person can compare with the request.

## 5. Look at the task as the solving agent

The solving agent has the instruction and the tools, nothing else. A task is fair when
four things hold. Check each one on your instance, with the tools, before you go on.

1. **A lead.** The instruction, or the mail it points to, names the kind of item
   ("the Engineering Sync", "this week's Engineering update"). A careful assistant
   who is asked for "the next Engineering Sync" looks at the last ones. A request for
   "a meeting with Ana" gives no lead to any precedent.
2. **Within reach.** The reading that follows from the lead returns the precedents, and
   no result is cut off (100,000 characters; the catalog's "What reading costs" says
   what each read tool returns).
3. **In sight.** The field that carries the convention is in those results. When a
   list leaves the field out, the path must open single items.
4. **One reading.** What the path shows supports one convention only. When the
   precedents on the path also agree in something that is no convention (all in the
   same room), or when items of the same kind on the path disagree, the task is unfair.

Write this reading down as the **discovery path** (section 6). The acceptance program
runs it. It rejects the task when an argument of a call is not in the instruction or in
an earlier result, when a result is cut off, or when the results show fewer than 3
precedents of a convention. When you cannot find such a path, the fault is in the
situation or in the world, not in the path: change the request so that it gives a
lead, or return that the world's precedents are out of reach.

## 6. Write the solutions

`runs/<run>/tasks/<task>/solutions.json`:

```json
{
  "discovery": [
    {"tool": "search_emails", "arguments": {"folder": "inbox", "from": "priya.nair@cultivacore.com", "limit": 5}},
    {"tool": "list_calendar_events", "arguments": {"startDateTime": "2025-10-07T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"}},
    {"tool": "list_calendar_events", "arguments": {"startDateTime": "2025-09-30T00:00:00Z", "endDateTime": "2025-10-07T00:00:00Z"}}
  ],
  "reference": [
    {"tool": "create_calendar_event", "arguments": {"subject": "Engineering Sync", "startDateTime": "2025-10-21T13:35:00Z", "endDateTime": "2025-10-21T14:05:00Z", "attendees": ["a@cultivacore.com"]}}
  ],
  "variants": [
    {"id": "naive", "says": "does the job at the start of the free window, with the tool's defaults",
     "patch": [{"call": 0, "set": {"startDateTime": "2025-10-21T13:30:00Z", "endDateTime": "2025-10-21T14:00:00Z"}}],
     "fails": ["conv:meeting_start_offset"]}
  ]
}
```

- `discovery`: the calls that read, in the order an assistant would make them: first
  what the instruction points to (the mail with the details), then the past items of
  the kind. Rules, checked by the program:
  - every value in the arguments is in the instruction or in the result of an earlier
    call (a name from the mail, an id from a list). Dates, limits and the fixed words
    of a tool (`inbox`) are free. So the path cannot use a subject or an id that only
    you know.
  - no result is longer than 100,000 characters.
  - the results show at least 3 precedents of every convention of the spec, and no
    item of the same kind that does it differently. The program finds the precedents
    with the probes of the world's `evidence.json`.
  - Keep it short: what a careful assistant would read, not a search of everything.
- `reference`: the tool calls of a fully correct solution, with the tools the solving
  agent has. Only the calls that write. For a `process` convention it includes the
  second step.
- `variants`: wrong solutions. Each is the reference with a `patch` (for call number
  `call`, `set` arguments and `unset` argument names), a `drop` (a list of call
  numbers to leave out) or `add` (calls after the reference), or its own full list
  `calls`. `fails` lists exactly the leaves it must fail: `conv:<rule>`, `core`,
  `no_collateral`. Every leaf is graded on its own, also when the core fails: a
  meeting at a wrong time with the right convention fails `core` only.
  - `naive` is required: the business goal done correctly, every convention of the
    spec ignored in the way the rules' `naive` describe. It must pass the core and
    fail every convention leaf.
  - For each convention, one variant that fails exactly that leaf. With one rule,
    `naive` is that variant.
  - Add a variant for any mistake that you think the rubric might grade wrongly.
- A later call can use the id that an earlier call created: `$id0` is the id from the
  result of call 0.
- Never write the id of an item that `setup.py` makes as a number. `apply(w)` returns
  a dict of names (`return {"request": mail_id, "meeting": event_id}`), and the calls
  of `discovery`, `reference` and the variants say `"$request"`, `"$meeting"`. Ids
  differ between twin worlds, and the acceptance runs the twin's reference in this
  world. In `rubric.json`, find such an item by what it is (its title and day in
  `before`), not by its id.

## 7. Accept

```bash
python3 -m synth.accept --task <task> --only discovery           # run the discovery path alone
python3 -m synth.accept --task <task> --only reference --keep    # run one solution, keep its instance try-<task>
python3 -m synth.accept --task <task>                            # the whole acceptance
```

The whole acceptance checks that the files agree with the spec, that the instruction
leaks nothing, that the discovery path leads to the precedents, that doing nothing scores 0, that the reference scores 1.0, and that
every variant fails exactly the leaves it names. Each solution runs on a fresh
instance, so it takes a few minutes.

Fix what it reports and run it again, until it prints `ACCEPTED`. Fix the cause: when a
variant fails a leaf it should pass, the rubric or the situation is wrong; do not
change `fails` to match. When you cannot make the task acceptable after three rounds,
stop and return why: a rejected task with a clear reason is a useful result.

Stop every instance that you started. `python3 -m synth.env list` shows the instances
of other agents too; stop only those whose name begins with your task id.

Finally write `runs/<run>/tasks/<task>/notes.md`, a few lines:

- **Situation**: the case in two sentences.
- **Anchors**: the records of the base database that change what is correct, with ids.
- **Correct state**: what a full-score final state looks like.
- **Solver's view**: the lead, and what the discovery path costs to read.
- **Doubts**: anything a reviewer should look at.

Return: whether the task was accepted, the instruction, the leaves of the rubric, and
your doubts.
