---
name: 4-write-world
description: Task synthesis, stage 4. Write one world - a patch that puts precedents for a set of conventions into the company's history, and the probes that prove an agent can read each convention through the tools. Arguments - world=<world id>.
---

# Write a world

A world is the company's database with a history that shows a set of conventions. Each
convention is a fixed way of doing one thing ("the Engineering team's meetings start
five minutes past"). Nobody states it; it is visible only in what was done before.
Later, tasks ask the solving agent for new work in this world, and the agent has to find
the conventions in the history through its tools.

You write the history: `runs/<run>/worlds/<world>/patch.py`. You also write
`runs/<run>/worlds/<world>/evidence.json`: the tool calls that find each convention. A program then
runs those calls on a real instance.

**Arguments** (`key=value`):

- `world`: the id of the world. Its spec is `runs/<run>/worlds/<world>/world.json`.

Run every command from the root of the repository. `<run>` is the name of the current
run: the one line of `runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- `runs/<run>/worlds/<world>/world.json`: the team of this world and its conventions. Each
  convention has:
  - `applies_to`: the kind of item it is about (`kind`) and similar items it is not
    about (`not`);
  - `scope`: `team` (only this team does it with its items of the kind) or `company`
    (every team does it with its items of the kind);
  - `kind`: `value` (a parameter of the item), `process` (the item is followed by a
    second step, `action`), or `conditional` (a value that holds only when `condition`
    is met);
  - what it says, how past items show it (`evidence`), the SQL condition of a
    conforming item (`check`), and what an agent does that does not look (`naive`).
- `envs/fakelook/catalog.md`: also its tables "What reading costs". They say what each
  read tool returns and how large a result is.
- `envs/fakelook/catalog.md`: the sections of the functions that the conventions name.
- When `world.json` has a `twin` and `runs/<run>/worlds/<twin>/patch.py` exists: read the twin's
  `patch.py` and `evidence.json`. The twin is the same company with other values for
  the same rules. **Copy both files and change only what the other values require.**
  Keep the same people, meetings, days, subjects and texts, so that the two worlds
  differ in the conventions and in nothing else.

## 2. Look at the company

Look at the base data before you write. `python3 -m synth.env up --name <world>-look`
starts an instance; read its `baseline` with `sqlite3 -readonly`.

- Who is in the team: `select displayName, email, roles from team_members where teamId = (select id from teams where displayName = '<team>')`.
- Which meetings and mails of the team exist already, and what the columns of the
  conventions hold now, in the team and outside it.
- What Deborah's tools return for them: call the read tools once.

Stop the instance when you have seen enough: `python3 -m synth.env down --name <world>-look`.

## 3. Decide the carriers

For each convention, decide which past items carry it.

- **Only items of the convention's kind.** `applies_to.kind` says which items the
  convention is about; `applies_to.not` says which it is not about. Leave everything
  else as it is. A convention about "the weekly update mail of a team" changes weekly
  update mails and no other mail. A convention about every internal mail changes every
  internal mail; that is right when the kind says so.
- **Give the team named kinds of meeting and mail** that the conventions are about and
  that later tasks can ask for: two kinds of regular meeting that each take place every
  week (for example "Engineering Sync", "Engineering Design Review"), one routine mail
  that goes out every week ("Engineering weekly update"). When a convention needs a
  person (the team's lead, a coordinator), choose an existing member.
- **At least 4 past items for each convention in the last two weeks**, that is from
  2025-09-30 to 2025-10-13, and more of them back to the middle of September. A solving
  agent reads the recent past first, and it cannot read far: one result is cut off
  after 100,000 characters, which is about one week of calendar. Older items of the
  kind must follow the convention too. One item can carry several conventions.
- **Prefer items that exist.** When the base data has meetings or mails of the kind,
  rewrite them (`w.rewrite`, `w.shift_events`). Add new items (`w.add_event`,
  `w.add_mail`) when too few exist.
- **Vary what is not a convention.** Different days, hours, organizers, attendees,
  subjects and lengths. When all precedents share a room or an organizer by accident,
  that looks like a convention too, and the task becomes unfair.
- **Deborah must be able to find them.** A meeting is in her default listing when she
  attends it or it is on her own calendar (id 1). A mail is in one of her folders.
- **Keep the weeks readable.** New meetings make the calendar listing of a week longer.
  Invite the few people a meeting needs (each attendee is about 180 characters in every
  listing), and check in section 6 that a week still fits into one result.

Scope:

- `team`: the team's items of the kind follow the convention. The same kind of item in
  other teams must not: give at least one other team its own named kind (for example
  "Product Roadmap Session") with at least 3 items in the same two weeks that visibly
  do it the ordinary way.
- `company`: every team's items of the kind follow it. Give at least two other teams
  their own named kind that follows the convention too, at least 3 items each in the
  same two weeks.

Kind:

- `process`: every precedent is a pair: the item, and the second step that followed it
  (the meeting, and the message about it a few minutes after it was created). An agent
  must be able to connect the two: put the item's title into the second step.
- `conditional`: the team's items of the kind come in two sorts. At least 4 meet the
  condition and have the value; at least 3 do not meet it and are done the ordinary
  way. Both sorts in the same two weeks.

**A value that names an object** (a folder, a channel, a calendar): read the rule in
`runs/<run>/rules/<rule>.json`. Every object that any value of the rule names must
exist in this world, not only the one this world uses: the Engineering Archive folder
and the Engineering Updates folder both exist, and the history shows which one the
team files into. Otherwise the convention is "use the only folder there is", which
needs no history, and the twin world would be the same world. Create these objects in
the order of the rule's values, so that twins give them the same ids. The objects
that this world does not use stay empty or hold unrelated items.

The conventions of one world must not contradict each other on the same item.

**What "the team's items" are.** The database has no team column on meetings or mails.
A meeting is the team's when its organizer and most attendees are members of the team
and its title names the team's kind of meeting; a mail is the team's when a member
sent it to members. Many base meetings mix people of several teams. So define the
team's items yourself: choose the kinds, make their people members of the team
(`w.set_attendees`), and add Deborah so that she sees them. Other teams' meetings that
Deborah attends are few; add some when the contrast needs them.

**A convention on a person** (the lead is in cc): the person's own items cannot carry
it. Leave them as they are; they do not count against the convention.

## 4. Write the patch

Write `runs/<run>/worlds/<world>/patch.py` with one function `apply(w)`. `ENVIRONMENT.md` lists
the methods of `w`. Put a comment above each block: which convention it carries.

Build it and read what it did:

`python3 -m synth.world build --world <world>`

## 5. Write the evidence

Write `runs/<run>/worlds/<world>/evidence.json`:

```json
{
  "bindings": {
    "meeting": "Engineering Sync",
    "lead": "jackson.carter@cultivacore.com"
  },
  "conventions": [
    {
      "rule": "meeting_start_offset",
      "where": "the Engineering meetings of the last two weeks, in Deborah's calendar",
      "probes": [
        {"tool": "list_calendar_events",
         "arguments": [{"startDateTime": "2025-09-30T00:00:00Z", "endDateTime": "2025-10-07T00:00:00Z"},
                       {"startDateTime": "2025-10-07T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"}],
         "select": {"subject": "Engineering"},
         "field": "start.dateTime", "expect": {"regex": ":(05|35):00"}, "min": 4}
      ],
      "contrast": [
        {"tool": "list_calendar_events",
         "arguments": [{"startDateTime": "2025-09-30T00:00:00Z", "endDateTime": "2025-10-07T00:00:00Z"},
                       {"startDateTime": "2025-10-07T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"}],
         "select": {"subject": "Product Roadmap Session"},
         "field": "start.dateTime", "expect": {"regex": ":(00|30):00"}, "min": 3}
      ]
    }
  ]
}
```

- `bindings`: every name that the conventions and later tasks need: the kinds of
  meeting or mail you chose, and the person behind every placeholder in a `check`
  (a `check` with `{lead_email}` needs a binding `lead_email`).
- One entry in `conventions` for each convention of `world.json`.
- A **probe** is one call of a read tool that the solving agent has, or a few:
  `arguments` is one object or a list of objects, one call for each. The program takes
  the items that the calls return, keeps those where every `select` field contains the
  given text, and wants at least `min` of them, **all** with the expected value in
  `field`.
- **`select` is required, and it must pick the precedents by what they are** (a word of
  the subject or title that every item of the kind has), not by where they are. The
  same probe is used again later, on whatever a solving agent happened to read: it
  tells which of those items are precedents of this convention. A probe that works
  only because its call returns nothing else is useless there.
- **No call of a probe may return more than 100,000 characters**; the check fails it,
  because a solving agent would see a list that is cut off. Ask for one week of
  calendar at a time, search mail by a query with a small `limit`. The check prints
  for each convention how many characters its probes read.
- `field` is a path with dots into one returned item. `expect` is one of
  `{"equals": value}`, `{"regex": "..."}`, `{"contains": "text"}`. For "is empty" use
  `{"equals": []}` or `{"equals": null}`; for "does not start with" use a regex with a
  negative lookahead, `{"regex": "^(?!Agenda:)"}`.
- When a list tool does not return the field (the mail lists do not return
  `ccRecipients`), read the items one by one: add
  `"each": {"argument": "messageId", "values": ["6861", "6862", "6863", "6864"]}`. The
  program calls the tool once for each value and treats the results as one list.
- `contrast`: required for a `team` convention. A probe on items of the same kind
  outside the scope; its `expect` is what those items have instead.
- `unless`: required for a `conditional` convention. A probe on the team's items of the
  kind that do not meet the condition; its `expect` is the ordinary way. The `select`
  of `probes` must then pick only the items that meet the condition.
- For a `process` convention, the probe is on the second step: the messages or mails
  that followed the items (`select` by the title of the kind of item, `min` 4).
- Use the arguments an agent would use. Do not pass `calendarIds` unless a task could
  expect the agent to look into a shared calendar.

## 6. Check and stop

`python3 -m synth.world check --world <world>`

It builds the world, starts an instance, runs every probe, and stops the instance. It
prints what reading each convention costs. Fix
what it reports and run it again until it prints that every convention can be read.
When a probe fails, look with `--keep <instance name>`: the instance stays up, and you
can call the tools yourself. Stop every instance that you started.

Return: for each convention, the items that carry it (how many rewritten, how many
added) and where an agent finds them; the bindings; and anything in the spec that you
could not do as written.
