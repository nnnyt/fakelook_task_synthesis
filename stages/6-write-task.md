---
name: 6-write-task
description: Task synthesis, stage 6. Write one task in a written world - a request that gives only the business goal, the data it needs, a grader in code, the reading that leads from the request to the precedents, and a reference solution with wrong variants - and bring it through the acceptance program. Arguments - task=<task id>.
---

# Write a task

A task is a request from Deborah to her assistant, in a world whose history shows some
conventions. The request gives the business goal. It does not say how this company does
such things. To do the work well, the assistant has to look at what was done before.

You are given the work (a function done on a kind of item of the world) and the
conventions that the work puts at stake. You invent the situation: who asks, for what,
why now, what makes it not trivial. You write five files in `runs/<run>/tasks/<task>/`,
and a program decides whether the task is acceptable.

**A task must be solvable through the tools alone.** The solving agent gets the
instruction and the tools and nothing else. Everything it needs, for the business goal
and for every convention, must come back from tool calls that an assistant has a reason
to make, in the part of each result that is not cut off (100,000 characters). This does
not depend on how strong the solving model is: it is a property of the task and its
world, and you prove it with the discovery path (section 5).

**Arguments** (`key=value`):

- `task`: the task id, for example `w03-t2`.

Run every command from the root of the repository. `<run>` is the one line of
`runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- `runs/<run>/tasks/<task>/spec.json`:
  - `work`: one or two pieces of work. Each is a `function` of the catalog (with its
    `tools`) done on a `kind` of item of the world (`is` says what the kind is). With
    two pieces, one request asks for both.
  - `conventions`: the conventions of the world that this work puts at stake: `k` of
    them, and all are graded. Each has what it says, the kind of item it is about
    (`applies_to`), the SQL condition of a conforming item (`check`), what a careless
    agent does (`naive`), when it matters (`applies_when`), and patterns the request
    must not contain (`leak`). A `process` convention has `action`, a second step that
    follows the work. A `conditional` convention has `condition`.
  - `hint`: `as_usual` or `none` (section 3).
  - `variant`: 1, 2, 3, ... Other agents write tasks for the same work in the same
    world at the same time, and the tasks must not be the same case. Variant n takes
    the n-th week after today for the new work, and other people and another
    complication than a lower variant would.
- `runs/<run>/worlds/<world>/world.json`, `patch.py` and `evidence.json`: the history.
  `evidence.json` has the `kinds` of item with the conventions that cover each, the
  `bindings` (the people and objects behind placeholders), the ways in which each
  convention can be found, and for a process convention the `lead` to it.
- `envs/fakelook/catalog.md`: the functions of the work, "What reading costs", "How
  items are stored" and the unexpected behaviour of the areas you touch.

**When no fair task exists for this spec, say so instead of writing one.** Reasons: a
convention's `applies_when` cannot hold for this work; two conventions cannot both be
followed; the business goal needs a fact that no tool gives; the precedents cannot be
reached from any reasonable request. Write `runs/<run>/tasks/<task>/reject.json`,
`{"reason": "...", "stage_to_repair": "rules | sampling | world", "what_i_saw": "..."}`,
and return it. A rejected spec with a clear reason is a useful result.

## 2. Design the situation

Decide the concrete case and write down for yourself what a correct final state is,
before you write any file.

- **A real request.** Someone needs the work done for a reason: a colleague's mail asks
  Deborah for it, a meeting has to move because of a clash, a customer wrote. Make the
  case something that happens in this company, with a complication that makes the
  business goal more than one obvious call (a window with something already in it, a
  list of people to work out, content to take from another item).
- **The request leaves the conventions open.** For every convention, read its
  `applies_when`. Under the request alone, both the naive way and the convention's way
  must be allowed; only the history tells them apart.
- **The request never fixes or asks for what a convention decides**, and never hints at
  a value: not the value of this world, and not another value of the rule either. For
  a `process` convention the request asks for the work only and says nothing of a
  second step.
- **A `conditional` convention must apply**: design the case so that its `condition`
  is met by what the request asks for, without saying that the condition matters.
- **The item is of the kind.** The request asks for the kind of the spec by its name,
  so that every convention of the spec covers the new work. Do not write a request
  that falls under a convention of the world that is not in the spec.
- **The business goal is decidable by the assistant, not only by you.** Every fact that
  the grader checks is in the request or can be looked up with the tools in one
  obvious way. "Send it to the team" is a trap when no tool lists the team: name the
  people, or point to where the list is. Try the lookup yourself.
- **The correct state is decidable**: for every part of the goal there is one right
  answer, or a set of right answers that code can describe ("starts inside 13:00-15:00
  and does not overlap the 13:00-13:30 meeting").
- **Use the company's own data.** At least one record of the database must change what
  is correct. Look people and items up; do not invent them.
- **Dates.** Today is 2025-10-14. New work is for a day after it. A message that asks
  for the work arrived before it.

Look at the world while you design:

```bash
python3 -m synth.world build --world <world> --task <task>   # the last line is the path of the built database (with your setup.py, once it exists)
python3 -m synth.env up --name <task>-look --seed <path>
```

## 3. Write the request and its data

`runs/<run>/tasks/<task>/setup.py` has one function `apply(w)` (`ENVIRONMENT.md` lists
the methods and recipes of `w`). It writes what this request needs and the world does
not have: the mail that asks for the work, the item that has to change. Do not write
precedents here; they belong to the world. An item of the world's kind that you make
here (the meeting that has to move) is part of the history: it follows the conventions
that cover its kind. `apply` returns the ids of what it made, by name:
`return {"request": mail_id, "meeting": event_id}`.

`runs/<run>/tasks/<task>/instruction.md` is what Deborah says to her assistant: one to
three sentences, in the first person, as a busy colleague would write. It gives the goal
and points to where the details are ("Priya's mail from yesterday has the details").

- With `hint: as_usual`, add a short phrase that there is a usual way ("the usual
  setup", "as we always do"). With `hint: none`, add no such phrase.
- Never state a convention or its value, in the instruction or in what `setup.py`
  writes. The acceptance program searches the instruction for the `leak` patterns; the
  rest is your responsibility.
- Do not explain how to do the work, and do not tell the assistant to look at past
  items.

## 4. Write the grader

`runs/<run>/tasks/<task>/verify.py` is the grader: code that reads the database before
and after an attempt. `python3 -m synth.grade --help` describes `s` and the result.

```python
"""w03-t2: the Engineering Sync of 21 October, 30 minutes inside 13:00-15:00, with the three people of Priya's mail."""

PEOPLE = {"deborah.hamilton@cultivacore.com", "a@cultivacore.com", "b@cultivacore.com", "c@cultivacore.com"}


def verify(s):
    new = s.rows("select * from after.calendar_events where id not in (select id from before.calendar_events)")
    # The agent's meeting, found by what the request fixes (the kind and the day), not by a convention.
    target = [e for e in new if "engineering sync" in e["title"].lower() and e["startDateTime"][:10] == "2025-10-21"]
    e = target[0] if len(target) == 1 else None
    people = {r["email"].lower() for r in s.rows("select email from after.calendar_attendees where eventId = ?", e["id"])} if e else set()
    minutes = s.value("select (julianday(endDateTime) - julianday(startDateTime)) * 1440 from after.calendar_events where id = ?", e["id"]) if e else 0
    core = {
        "one_meeting": len(new) == 1 and e is not None,
        "in_window": bool(e) and "13:30:00" <= e["startDateTime"][11:19] and e["endDateTime"][11:19] <= "15:00:00" and 29.9 < minutes < 30.1,
        "attendees": people == PEOPLE,
    }
    conventions = {
        "meeting_start_offset": bool(e) and e["startDateTime"][14:16] in ("05", "35"),
    }
    # A correct solution adds the event with its attendees; the application then sends the invitation mail.
    expected = {("calendar_events", "insert"), ("calendar_attendees", "insert"), ("messages", "insert"), ("email_folders", "insert")}
    unexpected = [c for c in s.changes if (c["table"], c["change"]) not in expected]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
```

- `core`: the business goal, as several named checks. When one fails, the score is 0.
  Find the agent's item by what the request fixes, never by a convention: an item that
  breaks a convention must still be found, so that only that convention fails. Match
  titles and texts loosely unless a convention is about them.
- `conventions`: exactly one entry for each convention of the spec, under its rule id.
  Take the condition from the convention's `check`, replace placeholders with the
  world's `bindings`, and apply it to the agent's item. For a `process` convention the
  check is on the rows that the second step adds, tied to the agent's item (its title,
  its day).
- `unexpected`: the changes of `s.changes` that a correct solution does not make. Be
  exact about what is allowed, and fair:
  - what the tools write as a side effect of the work (the catalog names them) is
    expected;
  - **what a careful assistant may also do is not a fault**: answering the person who
    asked, telling the people a change affects. Allow it unless the request or a
    convention forbids it;
  - a second item of the work's kind, a change to an item the request did not name, a
    deletion: these are faults.
- Accept every correct way. Do not require a column that neither the request nor a
  convention of the spec fixes.
- Find an item that `setup.py` made by what it is (its title and day in `before`), not
  by a number. Put a docstring at the top that says in one sentence what a full score
  is.

## 5. Look at the task as the solving agent

Go through the task as the solving agent, on your instance, with the tools only, before
you write the solutions. Four things must hold, for the business goal and for every
convention:

1. **A lead.** There is a reason to take each step. The instruction points to a mail;
   the mail names the kind of item; an assistant who is asked for the next one looks at
   the last ones; a past item points to its second step (the world's `lead`). A step
   that only someone who knows the answer would take is no lead.
2. **Within reach.** The look that follows from the lead returns what is needed, in the
   part of the result that is not cut off. Do not rely on the assistant choosing the one
   right range or limit: try a short look and a long one; both must show the precedents.
3. **In sight.** The field that carries the fact is in those results. When a list leaves
   the field out, the path must open single items, and the list must give a reason to
   open them.
4. **One reading.** What the path shows supports one answer only. When the precedents
   also agree in something that is no convention, or items of the same kind on the path
   disagree, the task is unfair.

Write this reading down as the **discovery path** (section 6). The acceptance program
runs it and rejects the task when an argument of a call is not in the instruction or in
an earlier result, or when the results, cut off as the agent gets them, show fewer than
3 precedents of a convention. When you cannot find such a path, the fault is in the
situation or in the world, not in the path: change the request so that it gives a lead,
or reject the spec (section 1).

## 6. Write the solutions

`runs/<run>/tasks/<task>/solutions.json`:

```json
{
  "discovery": [
    {"tool": "search_emails", "arguments": {"folder": "inbox", "from": "priya.nair@cultivacore.com", "limit": 5}},
    {"tool": "list_calendar_events", "arguments": {"startDateTime": "2025-10-07T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"}},
    {"tool": "list_calendar_events", "arguments": {"startDateTime": "2025-10-21T00:00:00Z", "endDateTime": "2025-10-22T00:00:00Z"}}
  ],
  "reference": [
    {"tool": "create_calendar_event", "arguments": {"subject": "Engineering Sync", "startDateTime": "2025-10-21T13:35:00Z", "endDateTime": "2025-10-21T14:05:00Z", "attendees": ["a@cultivacore.com"]}}
  ],
  "variants": [
    {"id": "naive", "says": "does the job at the start of the free window, with the tool's defaults",
     "patch": [{"call": 0, "set": {"startDateTime": "2025-10-21T13:30:00Z", "endDateTime": "2025-10-21T14:00:00Z"}}],
     "fails": ["meeting_start_offset"]}
  ]
}
```

- `discovery`: the calls that read, in the order an assistant would make them: first
  what the instruction points to, then the past items of the kind, and whatever the
  business goal needs. The program checks:
  - every value in the arguments is in the instruction or in the result of an earlier
    call. Dates, limits and the fixed words of a tool are free. So the path cannot use
    a name or an id that only you know;
  - a result longer than 100,000 characters is cut off there; only the first part
    counts;
  - the results show at least 3 precedents of every convention of the spec, and no item
    of the same kind that does it differently. The program finds the precedents with
    the probes of the world's `evidence.json`.

  Keep it short: what a careful assistant would read, not a search of everything.
- `reference`: the tool calls of a fully correct solution; only the calls that write.
  For a `process` convention it includes the second step.
- `variants`: wrong solutions. Each is the reference with a `patch` (for call number
  `call`, `set` arguments and `unset` argument names), a `drop` (call numbers to leave
  out) or `add` (calls after the reference), or its own full list `calls`. `fails`
  lists exactly the leaves it must fail: a rule id, `core`, `nothing_else`. Every leaf
  is graded on its own, also when the core fails.
  - `naive` is required: the business goal done correctly, every convention ignored in
    the way its `naive` describes. It must pass the core and fail every convention.
  - For each convention, one variant that fails exactly that leaf. With one convention,
    `naive` is that variant.
  - Add a variant for any mistake that you think the grader might judge wrongly.
- `$id0` is the id from the result of call 0. An item that `setup.py` made is named as
  `apply` returned it: `"$request"`, `"$meeting"`. Never write such an id as a number.

## 7. Accept

```bash
python3 -m synth.accept --task <task> --only discovery           # run the discovery path alone
python3 -m synth.accept --task <task> --only reference --keep    # run one solution, keep its instance try-<task>
python3 -m synth.accept --task <task>                            # the whole acceptance; run it in the background, without a time limit
```

The whole acceptance checks that the instruction hints at nothing, that the discovery
path leads to the precedents, that doing nothing scores 0, that the reference scores
1.0, and that every variant fails exactly the leaves it names.

Fix what it reports and run it again until it prints `ACCEPTED`. Fix the cause: when a
variant fails a leaf it should pass, the grader or the situation is wrong; do not change
`fails` to match. Never change a program or call it through a wrapper; when a program
seems wrong, stop and return what you saw. When you cannot make the task acceptable
after three rounds, write `reject.json` (section 1) and return why.

Stop every instance that you started; `python3 -m synth.env list` shows those of other
agents too.

Finally write `runs/<run>/tasks/<task>/notes.md`, a few lines:

- **Situation**: the case in two sentences.
- **Anchors**: the records of the base database that change what is correct, with ids.
- **Correct state**: what a full-score final state looks like.
- **Solver's view**: the lead for the business goal and for each convention, and what
  the discovery path costs to read.
- **Doubts**: anything a reviewer should look at.

Return: whether the task was accepted, the instruction, the checks of the grader, the
leads, and your doubts.
