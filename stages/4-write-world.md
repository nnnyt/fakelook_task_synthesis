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

You write the history: `worlds/<world>/patch.py`. You also write
`worlds/<world>/evidence.json`: the tool calls that find each convention. A program then
runs those calls on a real instance.

**Arguments** (`key=value`):

- `world`: the id of the world. Its spec is `worlds/<world>/world.json`.

Run every command from the root of the repository.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- `worlds/<world>/world.json`: the team of this world and its conventions. Each
  convention has the rule, the scope (`team`: only this team does it; `company`:
  everyone does it), what it says, how past items show it (`evidence`), the SQL
  condition that a conforming row meets (`check`), and what an agent does that does not
  look (`naive`).
- `envs/fakelook/catalog.md`: the sections of the functions that the conventions name.
- When `world.json` has a `twin` and `worlds/<twin>/patch.py` exists: read the twin's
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

- **Prefer items that exist.** When the base data has meetings or mails of the team,
  rewrite the column of the convention on those (`w.rewrite`, `w.shift_events`). Add new
  items (`w.add_event`, `w.add_mail`) only when too few exist.
- **At least 4 past items for each convention**, all before 2025-10-14, most of them in
  the three months before. One item can carry several conventions.
- **Vary what is not a convention.** Different days, hours, organizers, attendees,
  subjects and lengths. When all precedents share a room or an organizer by accident,
  that looks like a convention too, and the task becomes unfair.
- **Deborah must be able to find them.** A meeting is in her default listing when she
  attends it or it is on her own calendar (id 1). A mail is in one of her folders.
- **Give the team one or two named kinds of meeting or mail** (for example "Engineering
  Sync", "Engineering weekly update") that later tasks can ask for. When a convention
  needs a person (the team's lead, a coordinator), choose an existing member.

Scope:

- `team`: the team's items follow the convention. Items of other teams must not: leave
  them, or rewrite them when the base data happens to follow it. You need at least 3
  items of other teams that visibly do it differently.
- `company`: items of all teams follow it. Rewrite the base data broadly (for example
  every event), so that an agent that samples any part of the history sees it.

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

Write `worlds/<world>/patch.py` with one function `apply(w)`. `ENVIRONMENT.md` lists
the methods of `w`. Put a comment above each block: which convention it carries.

Build it and read what it did:

`python3 -m synth.world build --world <world>`

## 5. Write the evidence

Write `worlds/<world>/evidence.json`:

```json
{
  "bindings": {
    "meeting": "Engineering Sync",
    "lead": "jackson.carter@cultivacore.com"
  },
  "conventions": [
    {
      "rule": "meeting_start_offset",
      "where": "the Engineering Sync meetings of the last three months, in Deborah's calendar",
      "probes": [
        {"tool": "list_calendar_events",
         "arguments": {"startDateTime": "2025-07-01T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"},
         "select": {"subject": "Engineering Sync"},
         "field": "start.dateTime", "expect": {"regex": ":(05|35):00"}, "min": 4}
      ],
      "contrast": [
        {"tool": "list_calendar_events",
         "arguments": {"startDateTime": "2025-07-01T00:00:00Z", "endDateTime": "2025-10-14T00:00:00Z"},
         "select": {"subject": "Sprint Planning"},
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
- A **probe** is one call of a read tool that the solving agent has. The program takes
  the items that the call returns, keeps those where every `select` field contains the
  given text, and wants at least `min` of them, **all** with the expected value in
  `field`. `field` is a path with dots into one returned item. `expect` is one of
  `{"equals": value}`, `{"regex": "..."}`, `{"contains": "text"}`. For "is empty" use
  `{"equals": []}` or `{"equals": null}`; for "does not start with" use a regex with a
  negative lookahead, `{"regex": "^(?!Agenda:)"}`.
- When a list tool does not return the field (the mail lists do not return
  `ccRecipients`), read the items one by one: add
  `"each": {"argument": "emailId", "values": ["6861", "6862", "6863", "6864"]}`. The
  program calls the tool once for each value and treats the results as one list.
- `contrast`: required for a `team` convention. A probe on items outside the scope; its
  `expect` is what those items have instead.
- Use the arguments an agent would use. Do not pass `calendarIds` unless a task could
  expect the agent to look into a shared calendar.

## 6. Check and stop

`python3 -m synth.world check --world <world>`

It builds the world, starts an instance, runs every probe, and stops the instance. Fix
what it reports and run it again until it prints that every convention can be read.
When a probe fails, look with `--keep <instance name>`: the instance stays up, and you
can call the tools yourself. Stop every instance that you started.

Return: for each convention, the items that carry it (how many rewritten, how many
added) and where an agent finds them; the bindings; and anything in the spec that you
could not do as written.
