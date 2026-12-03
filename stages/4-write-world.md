---
name: 4-write-world
description: Task synthesis, stage 4. Write one world - a patch that puts a history showing a set of conventions into the company's database, and the probes that prove a solving agent meets each convention when it looks through its tools. Arguments - world=<world id>.
---

# Write a world

A world is the company's database with a history that shows a set of conventions. Each
convention is a fixed way of doing one thing ("the Sales team's meetings start five
minutes past"). Nobody states it; it is visible only in what was done before. Later,
tasks ask the solving agent for new work in this world, and the agent has to find the
conventions in the history through its tools.

You write two files in `runs/<run>/worlds/<world>/`: the history, `patch.py`, and
`evidence.json`: the kinds of item the world has, and the ways in which an agent would
look for each convention. A program runs those ways on a real instance.

**The one question to keep asking: will an agent that looks see it?** The solving agent
has the tools of the account and nothing else. It does not know where you put the
precedents or how far back they go. It asks in its own way (the newest items, the last
week, the last two months, a search for a name), and a result longer than 100,000
characters is cut off. Whatever reasonable way it asks, the precedents must be in what
comes back. You decide where the data is, so this is in your hands: read what each tool
returns and in which order, and put the precedents where a look finds them. Which model
solves the task later does not matter; what the tools return does.

**Arguments** (`key=value`):

- `world`: the world's id, for example `w03`.

Run every command from the root of the repository. `<run>` is the one line of
`runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- `runs/<run>/worlds/<world>/world.json`: the team and the conventions. Each convention
  has:
  - `says`: the convention with its value;
  - `applies_to`: the kind of item it is about (`kind`) and similar items it is not
    about (`not`);
  - `scope`: `team` (only this world's team does it with its items of the kind),
    `company` (every team does it) or `user` (it is the logged-in user's own way with
    her own items);
  - `kind`: `value` (a parameter of the item), `process` (the item is followed by a
    second step, `action`) or `conditional` (the value holds only when `condition` is
    met);
  - `functions`: the work that puts it at stake;
  - `evidence`: how past items show it; `check`: the SQL condition of a conforming
    item; `naive`: what an agent does that does not look.
- `rules/<set>/<rule>.json` for each convention (`world.json` names the set in
  `rules`): all values of the rule, not only the one drawn.
- `envs/fakelook/catalog.md`, for every area the conventions touch: the functions, "What
  reading costs" (by what each read tool finds items, in which order, how large a
  result is), "What the account can reach", "How items are stored", and the unexpected
  behaviour.
- `python3 -m synth.world recipes`: the recipes that write past items.

**When a convention cannot be made readable in this environment** (its precedents would
be out of reach of every tool, an object it needs cannot exist for this team, two
conventions of the world contradict each other on the same item), do not bend it and do
not change `world.json`. Write `runs/<run>/worlds/<world>/reject.json`,
`{"reason": "...", "rule": "<rule id>", "stage_to_repair": "explore | rules | sampling", "what_i_saw": "..."}`,
stop, and return it. A rejected world with a clear reason is a useful result.

## 2. Look at the company

`python3 -m synth.env up --name <world>-look` starts an instance of the base data; read
its `baseline` with `sqlite3 -readonly`, and call the read tools as the solving agent
would.

- Who is in the team, and who else the conventions need.
- Which items of the conventions' kinds exist already, and what the columns of the
  conventions hold now, in the scope and outside it.
- What the account's tools return for them, in which order, and how much.

Stop the instance when you have seen enough.

## 3. Decide the kinds of item

A convention is about a kind of item; a world makes that concrete. Decide the **named
kinds of item** of this world: things that happen again and again and that a later task
can ask for the next one of ("the Sales Pipeline Review", "the Operations weekly
update", "onboarding tasks for a new hire").

- For each kind, decide **which conventions cover it**: every convention whose
  `applies_to.kind` describes the kind, in whose scope it lies, and whose `not` does
  not exclude it. This is a matter of meaning, and it must be honest: when two
  conventions are both about "the regular meetings of a team", every regular meeting
  of the team follows both. Later, a task about a kind is graded on exactly the
  conventions that cover it.
- Give the scope's subject at least two kinds where the conventions allow it, so that
  tasks differ. Conventions that share a function are meant to meet on the same kind
  when their meaning allows it.
- Every convention covers at least one kind.
- When a convention needs a person or an object (the team's lead, the team's folder),
  choose an existing one or create the object, and record it in `bindings`.

## 4. Decide the precedents

For each kind, the past items that carry its conventions.

- **Only items of the kind.** Leave everything that `applies_to.not` names, and
  everything else, as it is.
- **No item of a kind, old or new, breaks a convention that covers it.**
- **Enough, and where every look finds them.** The catalog says what each read tool
  returns first and where it stops. An agent that asks for the newest items must see
  at least three precedents; so must one that asks for a long stretch and gets a
  result that is cut off. For a tool that lists a date range, put precedents into
  every week of the last two months before the application's date. For a tool that
  returns the newest N items of a place, the precedents must be among them, so the
  place must not be busy with other things.
- **Keep the results small.** Every item you add makes every listing longer and pushes
  other items past the cut. Add what the conventions need and no more.
- **Prefer items that exist.** When the base data has items of the kind, change them
  (`w.update`). Add new ones with the recipes when too few exist.
- **Vary what is not a convention**: days, hours, authors, people, wording, lengths.
  When all precedents share something by accident, that looks like a convention too.
- **The account must be able to find them.** The catalog's "How items are stored" says
  when the tools show an item.

By scope:

- `team`: the team's items of the kind follow the convention; the same kind of item in
  other teams must not. Give at least one other team its own named kind with items in
  the same period that visibly do it the ordinary way.
- `company`: every team's items of the kind follow it. Give at least two other teams
  their own named kind that follows it too.
- `user`: the logged-in user's own items of the kind follow it.

By kind of convention:

- `process`: every precedent is a pair: the item, and the second step that followed
  it. **The agent needs a lead from the item to the second step**: it looks at past
  items of the work because it was asked for that work, and nothing tells it to look
  elsewhere as well. So one of these must hold, and you say in `evidence.json` (`lead`)
  which:
  - the second step turns up in the same look that finds the items; or
  - every past item points to it in a field the agent reads anyway (the last line of
    the meeting's description says where it was announced).
- `conditional`: the items of the kind come in two sorts. At least 4 meet the
  condition and have the value; at least 3 do not meet it and are done the ordinary
  way. Both sorts throughout the period.

**A value that names an object** (a folder, a channel, a list): every object that any
value of the rule names must exist in this world, not only the one this world uses.
Otherwise the convention is "use the only one there is", which needs no history.

## 5. Write the patch

`runs/<run>/worlds/<world>/patch.py` has one function `apply(w)`. Put a comment above
each block: which kind and which conventions it carries. Build it and read what it did:

`python3 -m synth.world build --world <world>`

## 6. Write the evidence

`runs/<run>/worlds/<world>/evidence.json`:

```json
{
  "bindings": {"lead_email": "jackson.carter@cultivacore.com"},
  "kinds": [
    {"name": "Engineering Sync", "is": "the weekly sync meeting of the Engineering team",
     "conventions": ["meeting_start_offset", "meeting_channel_announce"]},
    {"name": "Engineering Design Review", "is": "the Engineering team's review of one design, every week",
     "conventions": ["meeting_start_offset", "meeting_channel_announce"]}
  ],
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
  with `{lead_email}` needs a binding `lead_email`), and any other name a task needs.
- `kinds`: the kinds of item **that a task can ask for**, each with `name` (the words
  the items carry), `is` (one sentence) and `conventions` (the rule ids that cover it).
  List a kind only when its own past items show every one of its conventions at least
  three times. The next stage plans the tasks from this list.
- `conventions`: one entry for each convention of `world.json`.
- A **probe** is one way in which an agent might look: one call of a read tool that the
  solving agent has, or a few (`arguments` is one object or a list of objects). The
  program takes the items that the calls return, keeps those where every `select` field
  contains the given text, and wants at least `min` of them, **all** with the expected
  value in `field`.
- **`select` is required, and it picks the precedents by what they are** (a word that
  every item of the kind carries), not by where they are. The same probe is used again
  later on whatever a task's reading returned, to tell which items are precedents. So
  `select` and `expect` must be right for every item of the kind, wherever it turns
  up: an `expect` that names one company or one meeting marks the items of every other
  one as breaking the convention. The check applies each probe to everything the
  world's other probes read with the same tool.
- `exclude` is optional: the same form as `select`; an item where one of its fields
  contains the given text is left out. Use it for items of the kind that say nothing
  about the convention because the thing it decides is not done yet (an invitation
  that nobody answered, a draft). A task's own open item is such an item. Never use it
  to hide an item that breaks the convention.
- **Every convention needs at least two different ways of looking**, and every probe
  wants at least 3 precedents (`min` 3 or more; the check refuses less). An agent that
  sees one or two items sees no convention. For a tool that lists a date range, the
  check wants one probe that is a single call for the last week (at most 8 days,
  ending today) and one that is a single call for the last two months (at least 50
  days, ending today). For other tools, use the ways the tool offers: the default
  call, a search by the kind's name, a larger limit.
- **A probe sees what the agent sees.** A result longer than 100,000 characters is cut
  off, and only the items in the first part count. When a look shows fewer than 3, do
  not narrow the probe to fit: put the precedents where that look finds them.
- `field` is a path with dots into one returned item. `expect` is one of
  `{"equals": value}`, `{"regex": "..."}`, `{"contains": "text"}`. For "is empty" use
  `{"equals": []}` or `{"equals": null}`; for "does not start with" use a regex with a
  negative lookahead.
- When a list tool does not return the field, read the items one by one: add
  `"each": {"argument": "<name>", "values": ["<id>", "<id>", "<id>"]}`. The program
  calls the tool once for each value and treats the results as one list. The list must
  then give the agent a reason to open the items.
- `contrast`: required for a `team` convention: a probe on items of the same kind
  outside the team; its `expect` is what those items have instead.
- `unless`: required for a `conditional` convention: a probe on the items of the kind
  that do not meet the condition; its `expect` is the ordinary way. The `select` of
  `probes` must then pick only the items that meet the condition.
- `lead`: for a `process` convention, one sentence: how the agent gets from the item to
  the second step. The probes are on what the agent meets: on the second steps when
  the same look finds them, on the pointer when the items point to them. The second
  steps themselves must exist all the same.
- Use the arguments an agent would use: nothing that only someone who knows the answer
  would pass.

## 7. Check and stop

`python3 -m synth.world check --world <world>` (timeout 5 minutes)

It builds the world, starts an instance, runs every probe as an agent would get it, and
stops the instance. Fix what it reports and run it again until it prints that every
convention can be read. Fix the data, not the probe. To look at a failing probe
yourself, add `--keep <instance name>`: the instance stays up.

The two files are the whole world: whoever has them can build and check it. Do not
leave part of the work in a script outside them.

Then look once as a stranger would. Start an instance of the world, forget what you
wrote, and ask the tools for the past of each kind in two or three ways that are not
your probes. Say in your return what you saw. Stop every instance that you started.

Return: the kinds with their conventions; for each convention the items that carry it
(how many changed, how many added) and the ways an agent finds them; for a process
convention the lead; the bindings; and anything you could not do as written.
