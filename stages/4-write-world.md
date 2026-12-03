---
name: 4-write-world
description: Task synthesis, stage 4. Write a pair of twin worlds - for each, a patch that puts precedents for a set of conventions into the company's history, and the probes that prove a solving agent meets each convention when it looks. Arguments - world=<pair id>.
---

# Write a pair of twin worlds

A world is the company's database with a history that shows a set of conventions. Each
convention is a fixed way of doing one thing ("the Engineering team's meetings start
five minutes past"). Nobody states it; it is visible only in what was done before.
Later, tasks ask the solving agent for new work in this world, and the agent has to find
the conventions in the history through its tools.

You write a **pair of twin worlds**, `<pair>a` and `<pair>b`: the same company, the same
team, the same rules, and another value for every rule. A task is later asked in both
with the same words; only the history tells what is right. So the two worlds must be
the same in everything but the conventions.

For each of the two you write the history, `runs/<run>/worlds/<world>/patch.py`, and
`runs/<run>/worlds/<world>/evidence.json`: the ways in which an agent would look for
each convention. A program runs those on a real instance.

**The one question to keep asking: will an agent that looks see it?** The solving agent
has the tools of the account and nothing else. It does not know where you put the
precedents or how far back they go. It asks in its own way (the last week, the last
two months, a search for a name), and a result longer than 100,000 characters is cut
off after that. Whatever it asks, the precedents must be in what comes back. You decide
where the data is, so this is in your hands: read what each tool returns and in which
order, and put the precedents where a look finds them.

**Arguments** (`key=value`):

- `world`: the id of the pair, for example `w01`. The specs are
  `runs/<run>/worlds/w01a/world.json` and `runs/<run>/worlds/w01b/world.json`.

Run every command from the root of the repository. `<run>` is the name of the current
run: the one line of `runs/CURRENT`.

## 1. Read

- `ENVIRONMENT.md`. Read the whole file.
- Both `world.json`: the team and its conventions. The two list the same rules with
  different values. Each convention has:
  - `applies_to`: the kind of item it is about (`kind`) and similar items it is not
    about (`not`);
  - `scope`: `team` (only this team does it with its items of the kind) or `company`
    (every team does it with its items of the kind);
  - `kind`: `value` (a parameter of the item), `process` (the item is followed by a
    second step, `action`), or `conditional` (a value that holds only when `condition`
    is met);
  - what it says, how past items show it (`evidence`), the SQL condition of a
    conforming item (`check`), and what an agent does that does not look (`naive`).
- `runs/<run>/rules/<rule>.json` for each rule: all its values, not only the two that
  were drawn.
- `envs/fakelook/catalog.md`: the sections of the functions that the conventions name,
  the unexpected behaviour, and the tables "What reading costs": what each read tool
  finds items by, in which order it returns them, and how large a result is.

**Write world `a` first and bring it through the check. Then write world `b` as a copy:
the same `patch.py` and `evidence.json` with only the values changed.** Keep the same
people, meetings, days, subjects and texts.

**When a convention cannot be made readable in this environment** (the precedents would
be out of reach of every tool, an object it needs cannot exist for this team), do not
bend it and do not change `world.json`. Write `runs/<run>/worlds/<world>/reject.json`
for both worlds, `{"reason": "...", "rule": "<rule id>", "what_i_saw": "..."}`, stop,
and return it. A rejected world with a clear reason is a useful result: it tells the
people who keep the pipeline which stage to repair.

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
- **Precedents in every week of the last two months**, from 2025-08-18 to 2025-10-13:
  for each convention at least 2 items in each week. Nobody knows how far back an
  agent looks. One asks for the last week. Another asks for everything since
  September, gets a result that is cut off after 100,000 characters, and sees only
  the beginning of it: a calendar listing is oldest first, so that is the first week or
  ten days of its range, not the last. With precedents in every week, each of them
  sees at least three. One item can carry several conventions, and no item of the
  kind, old or new, may break one.
- **Prefer items that exist.** When the base data has meetings or mails of the kind,
  rewrite them (`w.rewrite`, `w.shift_events`). Add new items (`w.add_event`,
  `w.add_mail`) when too few exist.
- **Vary what is not a convention.** Different days, hours, organizers, attendees,
  subjects and lengths. When all precedents share a room or an organizer by accident,
  that looks like a convention too, and the task becomes unfair.
- **Deborah must be able to find them.** A meeting is in her default listing when she
  attends it or it is on her own calendar (id 1). A mail is in one of her folders.
- **Keep the listings small.** Every meeting you add makes every listing longer, and
  pushes other items past the cut. Add what the conventions need and no more; invite
  the three or four people a meeting needs (each attendee is about 180 characters in
  every listing). A week of Deborah's calendar should stay under 80,000 characters.

Scope:

- `team`: the team's items of the kind follow the convention. The same kind of item in
  other teams must not: give at least one other team its own named kind (for example
  "Product Roadmap Session") with items in the same weeks (at least one a week) that visibly
  do it the ordinary way.
- `company`: every team's items of the kind follow it. Give at least two other teams
  their own named kind that follows the convention too, at least one item a week each, in the
  same weeks.

Kind:

- `process`: every precedent is a pair: the item, and the second step that followed it
  (the meeting, and the message about it a few minutes after it was created). Put the
  item's title into the second step.
  **The agent needs a lead from the item to the second step.** It looks at past
  meetings because it was asked for a meeting; nothing tells it to look into a mail
  folder or a team channel as well. So one of these must hold, and you say in
  `evidence.json` (`lead`) which:
  - the second step turns up in the same look that finds the items (a mail with the
    meeting's title in its subject turns up when the agent searches mail for that
    title, as it does to find the request); or
  - every past item points to it in a field that the agent reads anyway: the last line
    of the meeting's description says "Announced in the Meetings channel", the
    routine mail's last line says "Filed under Engineering Updates".
  A second step that only a search of an unrelated place could find is out of reach,
  however readable it is there.
- `conditional`: the team's items of the kind come in two sorts. At least 4 meet the
  condition and have the value; at least 3 do not meet it and are done the ordinary
  way. Both sorts in every week.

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
      "where": "the Engineering meetings in Deborah's calendar, every week since the middle of August",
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
- **Each probe is one way in which an agent might look, and every convention needs at
  least two different ways.** For a tool that lists a date range, the check wants one
  probe that is a single call for the last week (at most 8 days, ending today) and
  one that is a single call for the last two months (at least 50 days, ending
  today). Add the other ways you can think of: a search by the kind's name, a search
  in the Sent folder.
- **Every probe wants at least 3 precedents** (`min` 3 or more; the check refuses less).
  An agent that sees one or two items sees no convention. When a look shows fewer,
  do not narrow the probe to fit: put more precedents where that look finds them, or
  let `select` take all the team's items of the kind instead of one named meeting.
- **A probe sees what the agent sees.** A result longer than 100,000 characters is cut
  off, and only the items in the first part count. The long look back will be cut:
  that is intended, and the precedents must be in what is left.
- `lead`: for a `process` convention, one sentence: how the agent gets from the item
  to the second step (see section 3).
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
- For a `process` convention, the probes are on what the agent meets. When the lead is
  "the same look finds it", they are on the second steps (the mails with the title in
  the subject). When the lead is a pointer on the items, they are on the pointer (the
  description of the past meetings ends with "Announced in ..."): the agent learns the
  convention there, whether or not it can read the place it points to. The second
  steps themselves must exist all the same.
- Use the arguments an agent would use. Do not pass `calendarIds` unless a task could
  expect the agent to look into a shared calendar.

## 6. Check and stop

`python3 -m synth.world check --world <world>`, for `a`, then for `b`.

It builds the world, starts an instance, runs every probe as an agent would get it,
and stops the instance. Fix what it reports and run it again until it prints that
every convention can be read. Fix the data, not the probe: when the long look back
shows too few precedents, the precedents are in the wrong weeks or the listing is too
long. When a probe fails, look with `--keep <instance name>`: the instance stays up,
and you can call the tools yourself. Stop every instance that you started.

The two files are the whole world: whoever has them can build and check it. Do not
leave a part of the work in a script outside them; ids that `evidence.json` needs are
written into it.

Then look once as a stranger would. Start an instance of world `a`, forget what you
wrote, and ask the tools for the past of each kind of item in two or three ways that
are not your probes. Say in your return what you saw.

Return: for each convention, the items that carry it (how many rewritten, how many
added) and the ways an agent finds them; for a process convention, the lead; the
bindings; what differs between `a` and `b`; and anything you could not do as written.
