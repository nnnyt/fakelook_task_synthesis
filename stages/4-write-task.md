---
name: 4-write-task
description: Task synthesis, stage 4. Write one task from its spec - a history that shows the spec's conventions, a request that gives only the business goal, a grader in code, the reading that leads from the request to the precedents, and a reference solution with wrong variants - and bring it through the two checking programs. Arguments - task=<task id>.
---

# Write a task

A task is a request from Deborah to her assistant, in a company whose history shows some
conventions. A convention is a fixed way of doing one thing ("the Sales team's meetings
start five minutes past"). Nobody states it; it is visible only in what was done before.
The request gives the business goal and does not say how this company does such things.
To do the work well, the assistant has to look at the past through its tools.

You are given the conventions: `k` of them. You write the **world** (the history that
shows exactly these conventions) and the **task** in it (a request whose work needs every
one of them, and a grader). Seven files in `runs/<run>/tasks/<task>/`; two programs check
them.

**The one question to keep asking: will an agent that looks see it?** The solving agent
gets the instruction and the tools of the account, and nothing else. It does not know
where you put the precedents or how far back they go. It asks in its own way (the newest
items, the last week, the last two months, a search for a name), and a result longer
than 100,000 characters is cut off. Whatever reasonable way it asks, what it needs must
be in what comes back. This does not depend on how strong the solving model is: it is a
property of the task, you decide where the data is, and you prove it with probes
(section 6) and a discovery path (section 9).

**Arguments** (`key=value`):

- `task`: the task id, for example `t007`.

Run every command from the root of the repository. `<run>` is the one line of
`runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- `runs/<run>/tasks/<task>/spec.json`:
  - `team`: the team of the conventions with scope `team`.
  - `conventions`: `k` conventions. Each has:
    - `says`: the convention with its value;
    - `applies_to`: the kind of item it is about (`kind`) and similar items it is not
      about (`not`);
    - `scope`: `team` (only the spec's team does it with its items of the kind),
      `company` (every team does it) or `user` (it is Deborah's own way with her own
      items);
    - `kind`: `value` (a parameter of the item), `process` (the item is followed by a
      second step, `action`) or `conditional` (the value holds only when `condition`
      is met);
    - `functions`: the work that puts it at stake; `applies_when`: when it matters;
    - `evidence`: how past items show it; `check`: the SQL condition of a conforming
      item; `naive`: what an agent does that does not look; `leak`: patterns the
      request must not contain.
  - `hint`: `as_usual` or `none` (section 7).
- `rules/<set>/<rule>.json` for each convention (`spec.json` names the set in `rules`):
  all values of the rule, not only the one drawn.
- `envs/fakelook/catalog.md`, for every area the conventions touch: the functions, "What
  reading costs" (by what each read tool finds items, in which order, how large a
  result is), "What the account can reach", "How items are stored", and the unexpected
  behaviour.
- `python3 -m synth.world recipes`: the recipes that write past items.

**When no fair task exists for this spec, say so instead of writing one.** Reasons: a
convention's precedents would be out of reach of every tool; an object it needs cannot
exist for this team; two conventions contradict each other; no honest request needs all
of them; the business goal needs a fact that no tool gives. Do not bend a convention and
do not change `spec.json`. Write `runs/<run>/tasks/<task>/reject.json`,
`{"reason": "...", "rule": "<rule id>", "stage_to_repair": "explore | rules | sampling", "what_i_saw": "..."}`,
stop, and return it. A rejected spec with a clear reason is a useful result.

## 2. Look at the company

`python3 -m synth.env up --name <task>-look` starts an instance of the base data; read
its `baseline` with `sqlite3 -readonly`, and call the read tools as the solving agent
would.

- Who is in the team, and who else the conventions need.
- Which items of the conventions' kinds exist already, and what the columns of the
  conventions hold now, in the scope and outside it.
- What the account's tools return for them, in which order, and how much.

## 3. Design the case

Decide the concrete case, and write down for yourself what a correct final state is,
before you write any file.

**The work needs every convention of the spec.** For each convention, its `applies_when`
must hold for what the request asks.

- When the conventions can meet on one item (they share a function, and one item can be
  of both kinds), ask for that one item.
- Otherwise the request is several pieces of work that belong together in one business
  goal (the meeting, and the mail that tells the customer about it). Do not staple
  unrelated errands together.
- A `conditional` convention must apply: design the case so that its `condition` is met
  by what the request asks for, without saying that the condition matters.
- **No single item gives the answer away.** A convention must take several past items
  to see. So an item that the business goal itself sends the agent to must not show
  what a convention decides:
  - Prefer work that makes a new item. When the work changes an existing item, that
    item must not carry the answer already (a task whose reminder is already "two days
    before" only has to keep the distance).
  - When the request or its mail points to a past item for a fact (the card to take
    the address from, the last mail to take the recipients from), choose one that the
    conventions are not about, or for a `conditional` convention one of the other sort.
    An agent that copies that item and looks no further must fail the convention.
- When the spec's team is not Deborah's own, the work is something she does with or for
  that team (their meeting, their channel, a member's request). The convention must
  still be the team's, visibly, and not her own.

**A real request.** Someone needs the work done for a reason: a colleague's mail asks
Deborah for it, a meeting has to move because of a clash, a customer wrote. Give the
business goal a complication that makes it more than one obvious call (a window with
something already in it, a list of people to work out, content to take from another
item).

- **The request leaves the conventions open.** Under the request alone, both the naive
  way and the convention's way must be allowed; only the history tells them apart. The
  request never fixes or asks for what a convention decides, and never hints at a value:
  not the drawn one, and not another value of the rule. For a `process` convention it
  asks for the work only and says nothing of a second step.
- **The business goal is decidable by the assistant, not only by you.** Every fact that
  the grader checks is in the request or can be looked up with the tools in one obvious
  way. "Send it to the team" is a trap when no tool lists the team: name the people, or
  point to where the list is. Try the lookup yourself.
- **The correct state is decidable**: for every part of the goal there is one right
  answer, or a set of right answers that code can describe ("starts inside 13:00-15:00
  and does not overlap the 13:00-13:30 meeting").
- **Use the company's own data.** At least one record of the base database must change
  what is correct. Look people and items up; do not invent them.
- **Dates.** Today is 2025-10-14. New work is for a day after it. A message that asks
  for the work arrived before it.

## 4. Decide the precedents

The past items that carry each convention.

- **Only items of the kind.** Leave everything that `applies_to.not` names, and
  everything else, as it is. The world shows the spec's conventions and no other: do
  not add a second regularity that the grader does not know.
- **No item of the kind, old or new, breaks the convention**, in its scope. That
  includes what you write for the request (the meeting that has to move).
- **Enough, and where every look finds them.** The catalog says what each read tool
  returns first and where it stops. An agent that asks for the newest items must see at
  least three precedents; so must one that asks for a long stretch and gets a result
  that is cut off. For a tool that lists a date range, put precedents into every week
  of the last two months before the application's date. For a tool that returns the
  newest N items of a place, the precedents must be among them.
- **Keep the results small.** Every item you add makes every listing longer and pushes
  other items past the cut. Add what the conventions need and no more.
- **Prefer items that exist.** When the base data has items of the kind, change them
  (`w.update`). Add new ones with the recipes when too few exist.
- **Vary what is not a convention**: days, hours, authors, people, wording, lengths.
  When all precedents share something by accident, that looks like a convention too.
- **Several conventions on one kind**: the same past items carry all of them.

By scope:

- `team`: the team's items of the kind follow the convention; the same kind of item in
  other teams must not. Give at least one other team items of the kind in the same
  period that visibly do it the ordinary way.
- `company`: every team's items of the kind follow it. Show it in at least three teams.
- `user`: Deborah's own items of the kind follow it.

By kind of convention:

- `process`: every precedent is a pair: the item, and the second step that followed it.
  **The agent needs a lead from the item to the second step**: it looks at past items
  of the work because it was asked for that work, and nothing tells it to look
  elsewhere as well. So one of these must hold, and you say in `evidence.json` (`lead`)
  which:
  - the second step turns up in the same look that finds the items; or
  - every past item points to it in a field the agent reads anyway (the last line of
    the meeting's description says where it was announced).
- `conditional`: the items of the kind come in two sorts. At least 4 meet the condition
  and have the value; at least 3 do not meet it and are done the ordinary way. Both
  sorts throughout the period.

**A value that names an object** (a folder, a channel, a list): every object that any
value of the rule names must exist in this world, not only the drawn one. Otherwise the
convention is "use the only one there is", which needs no history.

## 5. Write the patch

`runs/<run>/tasks/<task>/patch.py` has one function `apply(w)` (`ENVIRONMENT.md` lists
the methods and recipes of `w`). It writes, in two blocks with a comment above each:

1. the history: the precedents, and the items of other teams or of the other sort;
2. what the request needs: the mail that asks for the work, the item that has to change.

Never state a convention or its value in a text that you write here. `apply` returns the
ids of the items that the solutions must name: `return {"request": mail_id, "meeting": event_id}`.

`python3 -m synth.world build --task <task>` runs it and prints what it did.

## 6. Write the evidence and check the world

`runs/<run>/tasks/<task>/evidence.json`:

```json
{
  "bindings": {"lead_email": "jackson.carter@cultivacore.com"},
  "conventions": [
    {
      "rule": "meeting_start_offset",
      "where": "the Engineering meetings in the calendar, every week since the middle of August",
      "probes": [
        {"tool": "list_calendar_events",
         "arguments": {"startDateTime": "2025-10-07T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"},
         "select": {"subject": "Engineering"},
         "field": "start.dateTime", "expect": {"regex": ":(05|35):00"}, "min": 3},
        {"tool": "list_calendar_events",
         "arguments": {"startDateTime": "2025-08-18T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"},
         "select": {"subject": "Engineering"},
         "field": "start.dateTime", "expect": {"regex": ":(05|35):00"}, "min": 3}
      ],
      "contrast": [
        {"tool": "list_calendar_events",
         "arguments": {"startDateTime": "2025-10-07T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"},
         "select": {"subject": "Product Roadmap Session"},
         "field": "start.dateTime", "expect": {"regex": ":(00|30):00"}, "min": 1}
      ]
    }
  ]
}
```

- `bindings`: the person or object behind every placeholder in a `check` (a `check`
  with `{lead_email}` needs a binding `lead_email`).
- `conventions`: one entry for each convention of the spec.
- A **probe** is one way in which an agent might look: one call of a read tool, or a
  few (`arguments` is one object or a list of objects). The program takes the items
  that the calls return, keeps those where every `select` field contains the given
  text, and wants at least `min` of them, **all** with the expected value in `field`.
- **`select` is required, and it picks the precedents by what they are** (a word that
  every item of the kind carries), not by where they are. The same probe is used again
  on whatever the discovery path or a trial reads, to tell which items are precedents.
  So `select` and `expect` must be right for every item of the kind, wherever it turns
  up: an `expect` that names one company or one meeting marks the items of every other
  one as breaking the convention. The check applies each probe to everything the other
  probes read with the same tool.
- `exclude` is optional: the same form as `select`; an item where one of its fields
  contains the given text is left out. Use it for items of the kind that say nothing
  about the convention because the thing it decides is not done yet (an invitation that
  nobody answered, a draft, the request's own open item). Never use it to hide an item
  that breaks the convention.
- **Every convention needs at least two different ways of looking**, and every probe
  wants at least 3 precedents (`min` 3 or more). For a tool that lists a date range,
  the check wants one probe that is a single call for the last week (at most 8 days,
  ending today) and one that is a single call for the last two months (at least 50
  days, ending today). For other tools, use the ways the tool offers: the default call,
  a search by the kind's name, a larger limit.
- **A probe sees what the agent sees.** A result longer than 100,000 characters is cut
  off, and only the items in the first part count. When a look shows fewer than 3, do
  not narrow the probe to fit: put the precedents where that look finds them.
- `field` is a path with dots into one returned item. `expect` is one of
  `{"equals": value}`, `{"regex": "..."}`, `{"contains": "text"}`. For "is empty" use
  `{"equals": []}` or `{"equals": null}`; for "does not start with" use a regex with a
  negative lookahead.
- When a list tool does not return the field, read the items one by one: add
  `"each": {"argument": "<name>", "values": ["<id>", "<id>", "<id>"]}`. The list must
  then give the agent a reason to open the items.
- `contrast`: required for a `team` convention: a probe on items of the same kind
  outside the team; its `expect` is what those items have instead.
- `unless`: required for a `conditional` convention: a probe on the items of the kind
  that do not meet the condition; its `expect` is the ordinary way. The `select` of
  `probes` must then pick only the items that meet the condition.
- `lead`: for a `process` convention, one sentence: how the agent gets from the item to
  the second step. The probes are on what the agent meets: on the second steps when the
  same look finds them, on the pointer when the items point to them. The second steps
  themselves must exist all the same.
- Use the arguments an agent would use: nothing that only someone who knows the answer
  would pass.

`python3 -m synth.world check --task <task>` builds the world, starts an instance, runs
every probe as an agent would get it, and stops the instance. Fix what it reports and
run it again until it prints that every convention can be read. Fix the data, not the
probe. `--keep <instance name>` leaves the instance up, to look at a failing probe.

## 7. Write the request

`runs/<run>/tasks/<task>/instruction.md` is what Deborah says to her assistant: one to
three sentences, in the first person, as a busy colleague would write. It gives the goal
and points to where the details are ("Priya's mail from yesterday has the details").

- With `hint: as_usual`, add a short phrase that there is a usual way ("the usual way",
  "as we always do"), and nothing about what the way is or where to find it. With
  `hint: none`, add no such phrase.
- Never state a convention or its value. The acceptance program searches the instruction
  for the `leak` patterns; the texts in `patch.py` are your responsibility.
- Do not explain how to do the work, and do not tell the assistant to look at past
  items.

## 8. Write the grader

`runs/<run>/tasks/<task>/verify.py` is code that reads the database before and after an
attempt. `python3 -m synth.grade --help` describes `s` and the result.

```python
"""The Engineering Sync of 21 October, 30 minutes inside 13:00-15:00, with the three people of Priya's mail."""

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
  `bindings`, and apply it to the agent's item. For a `process` convention the check is
  on the rows that the second step adds, tied to the agent's item (its title, its day).
- `unexpected`: the changes of `s.changes` that a correct solution does not make. Be
  exact about what is allowed, and fair:
  - what the tools write as a side effect of the work (the catalog names them) is
    expected;
  - **what a careful assistant may also do is not a fault**: answering the person who
    asked, telling the people a change affects, and tidying the mail that asked for the
    work (a flag, a category, moving it to a folder). Allow it unless the request or a
    convention forbids it;
  - a second item of the work's kind, a change to an item the request did not name, a
    deletion: these are faults.
- Accept every correct way. Do not require a column that neither the request nor a
  convention fixes.
- **Free text is the agent's to write.** A check on a title or a body asks whether the
  thing is there ("some task is about the freeze window"), never whether a word is
  absent or appears exactly once: a correct answer with one more note in a body must
  not fail. Count items, not words. Try your checks against the reference with an
  extra sentence in every free text.
- Find an item that `patch.py` made by what it is (its title and day in `before`), not
  by a number. Put a docstring at the top that says in one sentence what a full score
  is.

## 9. Look at the task as the solving agent

Build the world, start an instance from it (`ENVIRONMENT.md`, "Worlds"), forget what you
wrote, and go through the task with the tools only. Four things must hold, for the
business goal and for every convention:

1. **A lead.** There is a reason to take each step. The instruction points to a mail;
   the mail names the kind of item; an assistant who is asked for the next one looks at
   the last ones; a past item points to its second step. A step that only someone who
   knows the answer would take is no lead.
2. **Within reach.** The look that follows from the lead returns what is needed, in the
   part of the result that is not cut off. Do not rely on the assistant choosing the one
   right range or limit: try a short look and a long one.
3. **In sight.** The field that carries the fact is in those results. When a list leaves
   the field out, the path must open single items, and the list must give a reason to
   open them.
4. **One reading.** What the path shows supports one answer only. When the precedents
   also agree in something that is no convention, or items of the same kind on the path
   disagree, the task is unfair.

When one does not hold, the fault is in the case or in the history: change them, not the
path.

## 10. Write the solutions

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

- `discovery`: the reading of section 9, as calls in the order an assistant would make
  them: first what the instruction points to, then the past items of the kind, and
  whatever the business goal needs. Keep it short: what a careful assistant would read,
  not a search of everything. The program checks:
  - every value in the arguments is in the instruction or in the result of an earlier
    call (dates, limits and the fixed words of a tool are free), so the path cannot use
    a name or an id that only you know;
  - a result longer than 100,000 characters is cut off there;
  - the results show at least 3 precedents of every convention and no item of the same
    kind that does it differently. The program finds them with your probes.
- `reference`: the tool calls of a fully correct solution; only the calls that write.
  For a `process` convention it includes the second step.
- `variants`: wrong solutions. Each is the reference with a `patch` (for call number
  `call`, `set` arguments and `unset` argument names), a `drop` (call numbers to leave
  out) or `add` (calls after the reference), or its own full list `calls`. `fails`
  lists exactly the leaves it must fail: a rule id, `core`, `nothing_else`. Every leaf
  is graded on its own, also when the core fails.
  - `naive` is required: the business goal done correctly, every convention ignored in
    the way its `naive` describes. It must pass the core and fail every convention.
  - For each convention, one variant that fails exactly that leaf. This proves that the
    task needs each of its `k` conventions and grades each on its own. With one
    convention, `naive` is that variant.
  - Add a variant for any mistake that you think the grader might judge wrongly, and
    one for a harmless extra that it must allow (`fails: []`).
- `$id0` is the id from the result of call 0. An item that `patch.py` made is named as
  `apply` returned it: `"$request"`, `"$meeting"`. Never write such an id as a number.

## 11. Accept

```bash
python3 -m synth.accept --task <task> --only discovery           # run the discovery path alone
python3 -m synth.accept --task <task> --only reference --keep    # run one solution, keep its instance try-<task>
python3 -m synth.accept --task <task>                            # the whole acceptance; run it in the background, without a time limit
```

The whole acceptance checks that the instruction hints at nothing, that the world passed
its check, that the discovery path leads to the precedents, that doing nothing scores 0,
that the reference scores 1.0, and that every variant fails exactly the leaves it names.

Fix what it reports and run it again until it prints `ACCEPTED`. Fix the cause: when a
variant fails a leaf it should pass, the grader or the case is wrong; do not change
`fails` to match. Never change a program or call it through a wrapper; when a program
seems wrong, stop and return what you saw. When you cannot make the task acceptable
after three rounds, write `reject.json` (section 1) and return why.

The files are the whole task: whoever has them can build and check it. Do not leave part
of the work in a script outside them. Stop every instance that you started.

Finally write `runs/<run>/tasks/<task>/notes.md`, a few lines:

- **Situation**: the case in two sentences.
- **Anchors**: the records of the base database that change what is correct, with ids.
- **Correct state**: what a full-score final state looks like.
- **History**: for each convention the items that carry it (how many changed, how many
  added), and for a process convention the lead.
- **Solver's view**: the lead for the business goal and for each convention, and what
  the discovery path costs to read.
- **Doubts**: anything a reviewer should look at.

Return: whether the task was accepted, the instruction, the checks of the grader, the
leads, and your doubts.
