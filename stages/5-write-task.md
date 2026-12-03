---
name: 5-write-task
description: Task synthesis, stage 5. Write one task for a pair of twin worlds - one request, the data it needs, and for each world the grading rubric, the reading that leads to the precedents, and a reference solution with wrong variants - and bring both through the acceptance program. Arguments - task=<pair task id> [feedback=<file>].
---

# Write a task for a pair of twin worlds

A task is a request from Deborah to her assistant, in a world whose history shows some
conventions. The request gives the business goal. It does not say how this company does
such things. To do the work well, the assistant has to look at what was done before.

You write the task twice: `<pair>a-tN` in world `a` and `<pair>b-tN` in its twin `b`.
The two have the same instruction and the same request, word for word. The worlds have
the same rules with other values, so what is right differs, and only the history says
which. You write five files in each of `runs/<run>/tasks/<task>/`, and a program decides
whether each task is acceptable.

**A task must be feasible.** After you, a fresh agent gets the instruction and the
tools and nothing else, is told to look at how things were done before, and tries the
task. If it cannot do all of it, the task is sent back or dropped. So write for that
agent: everything it needs, for the business goal and for every convention, must be
reachable from the instruction with the tools, by steps that an assistant has a reason
to take.

**Arguments** (`key=value`):

- `task`: the pair's task id, for example `w01-t2`. The two tasks are `w01a-t2` and
  `w01b-t2`; their specs are `runs/<run>/tasks/<task>/spec.json`.
- `feedback`: optional, a file. The task was written before and the fresh agent could
  not do it; the file says what it did and what it missed. Read it first, find the
  cause, and repair the task (section 8).

Run every command from the root of the repository. `<run>` is the name of the current
run: the one line of `runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- Both `spec.json`:
  - `family`: the kind of task: what the request is (`says`), what counts as done
    (`goal`), what must stay (`keep`).
  - `rules`: the conventions that this task needs: every convention of the world that
    is about this family's work. All of them are graded. Each has what it says, the
    kind of item it is about (`applies_to`), the SQL condition of a conforming item
    (`check`), what a careless agent does (`naive`), when it matters (`applies_when`),
    and patterns that the request must not contain (`leak`). A `process` convention
    has `action`: a second step that follows the work. A `conditional` convention has
    `condition`. The two specs have the same rules with different values.
  - `hint`: `as_usual` or `none` (section 3).
  - `variant`: 1, 2, 3, ... A world carries several tasks of the same family, written by
    different agents at the same time, and they must not be the same case. Take the
    variant as a number n: ask for the n-th of the team's named kinds of meeting or
    mail in `bindings` (start again at the first when there are fewer), put the new
    work into the n-th week after today, and choose other people and another
    complication (what blocks the window, who must come) than variant 1 would.
- For both worlds, `runs/<run>/worlds/<world>/world.json`, `patch.py` and
  `evidence.json`: the history. `evidence.json` has the `bindings` (the team's kinds
  of meeting or mail, the people and objects behind placeholders), the ways in which
  each convention can be found, and for a process convention the `lead` to it.
- `envs/fakelook/catalog.md`: the sections of the functions that the family names, the
  unexpected behaviour of their area, and "What reading costs".

**When no fair task exists for this spec, say so instead of writing one.** Reasons: a
rule's `applies_when` cannot hold in this family (the rule is about a request that asks
for no mail, and the family's request asks for one); two rules of the spec cannot both
be followed; the business goal needs a fact that no tool gives Deborah. Write
`runs/<run>/tasks/<task>/reject.json` for both tasks,
`{"reason": "...", "stage_to_repair": "rules | sampling | world | family", "what_i_saw": "..."}`,
and return it. A rejected spec with a clear reason is a useful result.

## 2. Design the situation

Decide the concrete case: which meeting or mail, which day, who, what window. Write
down for yourself what a correct final state is, before you write any file.

- **The request leaves the conventions open.** For every rule of the spec, read its
  `applies_when`. A start-time rule needs a window wider than the meeting; a rule on
  who is copied needs a request that names the recipients by role or team, not as a
  complete list. Under the request alone, both the naive way and the convention's way
  must be allowed. Only the history tells them apart.
- **The request never contradicts a convention, in either world.** When the request
  fixes something exactly, the request wins, and that rule cannot be graded. Read both
  worlds: a person who is "the lead in cc" in one of them must not be a named
  recipient; a start time that follows one world's pattern must not be given.
- **The request never asks for what a convention fixes.** The convention is what the
  assistant has to find. When the convention is "a confirmation goes to the lead after
  a meeting is set up", the request asks for the meeting and says nothing of a
  confirmation.
- **The business goal is decidable by the assistant, not only by you.** Every fact that
  the core checks grade is either in the request or can be looked up with the tools in
  one obvious way. "Send it to the team" is a trap when the tools show no list of the
  team: name the people, or make the request point to where the list is ("the same
  people as last week's update"). Try the lookup yourself with the tools.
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
to the world. `apply` returns the ids of what it made, by name.

The two tasks have the same `setup.py`, with one exception. An item of the team's kind
that you make here (the meeting that has to move) is part of the team's history: in
each world it follows that world's conventions (take the values from that world's
`world.json`), or the history contradicts itself. The mail that asks for the work is
the same in both, word for word.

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

The solving agent has the instruction and the tools, nothing else. Go through the task
as that agent, on your instance, with the tools, before you write the solutions. Four
things must hold, for the business goal and for every convention:

1. **A lead.** There is a reason to take each step. The instruction points to a mail;
   the mail names the kind of item ("the Engineering Sync"); an assistant who is asked
   for the next one looks at the last ones; a past item points to its second step (the
   world's `lead`). A step that only someone who knows the answer would take is no
   lead: nothing makes an assistant open a team channel because it was asked for a
   meeting.
2. **Within reach.** The look that follows from the lead returns what is needed, in the
   part of the result that is not cut off (100,000 characters; a calendar listing is
   oldest first). Do not rely on the assistant choosing the one right date range: try
   the last week and the last two months; both must show the precedents.
3. **In sight.** The field that carries the fact is in those results. When a list
   leaves the field out, the path must open single items, and the list must give a
   reason to open them.
4. **One reading.** What the path shows supports one answer only. When the precedents
   on the path also agree in something that is no convention, or when items of the
   same kind on the path disagree, the task is unfair.

Write this reading down as the **discovery path** (section 6). The acceptance program
runs it. It rejects the task when an argument of a call is not in the instruction or in
an earlier result, or when the results (cut off as the agent gets them) show fewer than
3 precedents of a convention. When you cannot find such a path, the fault is in the
situation or in the world, not in the path: change the request so that it gives a
lead, or reject the spec (section 1) and say that the world's precedents are out of
reach.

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
  - a result longer than 100,000 characters is cut off there, as for the agent; only
    the first part counts.
  - the results show at least 3 precedents of every convention of the spec, and no
    item of the same kind that does it differently. The program finds the precedents
    with the probes of the world's `evidence.json`.
  - It also reads whatever the business goal needs (the people, the free time on the
    day).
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

Do everything for task `a` first; then make task `b` from it (the same instruction and
request, this world's values in `rubric.json` and `solutions.json`).

```bash
python3 -m synth.accept --task <task> --only discovery           # run the discovery path alone
python3 -m synth.accept --task <task> --only reference --keep    # run one solution, keep its instance try-<task>
python3 -m synth.accept --task <task>                            # the whole acceptance
```

The whole acceptance checks that the files agree with the spec, that the instruction
leaks nothing, that the discovery path leads to the precedents, that doing nothing
scores 0, that the reference scores 1.0, that every variant fails exactly the leaves it
names, and that the twin's reference, run in this world, does the job and fails the
conventions whose values differ. Each solution runs on a fresh instance, so it takes a
few minutes. Run it for `a`, for `b`, and for `a` once more when `b` is written (the
twin check needs both).

Fix what it reports and run it again, until both print `ACCEPTED`. Fix the cause: when
a variant fails a leaf it should pass, the rubric or the situation is wrong; do not
change `fails` to match. Never change a program or call it through a wrapper; when a
program seems wrong, stop and return what you saw. When you cannot make the pair
acceptable after three rounds, write `reject.json` (section 1) and return why.

Stop every instance that you started. `python3 -m synth.env list` shows the instances
of other agents too; stop only those whose name contains your task ids.

Finally write `runs/<run>/tasks/<task>/notes.md` for each task, a few lines:

- **Situation**: the case in two sentences.
- **Anchors**: the records of the base database that change what is correct, with ids.
- **Correct state**: what a full-score final state looks like.
- **Solver's view**: the lead for the business goal and for each convention, and what
  the discovery path costs to read.
- **Doubts**: anything a reviewer should look at.

Return: for each of the two tasks whether it was accepted, the instruction, the leaves
of the rubric, the leads, and your doubts.

## 8. With `feedback`

The file holds the attempts of a fresh agent that was told to look at the past and
still did not do the whole task: its tool calls, what it wrote, the leaves it failed,
and for each missed convention how many precedents were in the results it got and
whether a result was cut off.

1. Find the cause in the calls. It did not look where the precedents are: the lead is
   missing or weak. It looked and the result was cut before the precedents: the world's
   data is in the wrong place. It saw the precedents and read them another way: the
   history supports two readings. It failed the business goal: a fact was out of reach
   or the rubric is too narrow.
2. When the cause is in the task (the request, the rubric), repair both tasks and run
   the acceptance again.
3. When the cause is in the world or in a rule, do not patch around it in the task.
   Write `reject.json` with `stage_to_repair` and what you saw.
