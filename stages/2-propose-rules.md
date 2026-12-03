---
name: 2-propose-rules
description: Task synthesis, stage 2. From the function catalog, propose company conventions (rules) - each one a fixed way of doing a kind of work that an agent can learn only from past items. Arguments - n=<number of new rules> [focus=<area or function>].
---

# Propose conventions

A **convention** is something a company or a team always does in the same way, without
anyone writing it down: "our meetings start five minutes past", "status mails always
copy the team lead". A new colleague learns it by looking at what was done before. Later
stages write tasks where the user asks for a piece of work and says nothing about the
convention; the solving agent must find it in the history and follow it.

You write rules. A **rule** is a kind of convention, with at least two **values**: two
companies that do the same thing in two different ways.

**Arguments** (`key=value`):

- `n`: how many new rules to write.
- `focus`: optional. An area (`calendar`, `mail`, `teams`), a function id of the
  catalog, or a kind of rule (`value`, `process`, `conditional`); write the rules there.

Run every command from the root of the repository.

## 1. Read

- `envs/fakelook/catalog.md`: every function of the environment and the parameters that
  were verified by experiment. Read the whole file, also the notes and the unexpected
  behaviour: they say what does not work.
- `families/*.json`: the kinds of task that later stages write, and
  `families/_items.json`: the kinds of item a task can be about (a team's regular
  meeting, a team's routine mail, ...). A family's `work` says which tool it uses
  on which kind of item. A rule is useful only when some family uses a tool of one of
  the rule's functions on one of the rule's items.
- `python3 -m synth.rules list`: the rules that exist. Do not write a second rule for
  the same parameters.

## 2. Three kinds of rule

- **`value`**: a parameter of the work itself always has the same value or pattern.
  "Team meetings are shown as tentative." "The weekly update has the lead in cc."
- **`process`**: the work is always followed by a second step with another function.
  "After a team meeting is put on the calendar, it is announced in the team's channel."
  The task's request asks for the work only; the second step is the convention.
- **`conditional`**: a value convention that holds only under a condition that can be
  seen on the item. "When someone from outside the team is invited, the meeting is
  held online." Items that do not meet the condition are done the ordinary way.

Write a mix. Of n rules, at least one fifth `process` and one fifth `conditional`, when
the catalog allows it.

## 3. What makes a good rule

1. **It says which items it is about.** A convention belongs to a kind of item, not to
   a table. "Routine mails are sent with high importance" was once turned into a
   company where all 6,000 mails are of high importance. Say it exactly: "the weekly
   update mail of a team". A convention may be about every item of a table (every
   internal mail ends with the sender's name and address); then say that. It is the
   statement that must be believable, whatever the number of rows.
2. **It is about `verified` parameters only.** A convention on a parameter that the
   solving agent cannot read from past items, or cannot set, cannot be followed. For a
   process rule this holds for the parameters of the second step.
3. **Every value differs from the naive way.** The naive way is what an agent does when
   it does not look at the history: it leaves the parameter out (so the application
   stores its default, see `stored default` in the catalog), takes the obvious choice
   (a meeting on the hour, a subject without a prefix), or does no second step. A value
   that the naive way produces is no convention: it would give points for nothing.
4. **Every value can be checked by a SQL condition.** "Mails are polite" cannot be
   checked. "The subject starts with `[ENG]`" can.
5. **An agent that looks will see it.** The solving agent has the tools and nothing
   else, and one result is cut off after 100,000 characters. Read the catalog's
   "What reading costs" and "What the account can reach" for every tool your rule
   depends on. A convention whose precedents sit in a busy channel, of which the tool
   returns the newest 50 messages, cannot be seen. A convention that shows only when
   each of 20 items is opened one by one is a poor rule. A convention about a place
   that Deborah's account cannot reach for most teams needs `teams` (section 4).
6. **A second step needs a lead.** For a `process` rule: the agent looks at past
   meetings because it was asked for a meeting; nothing tells it to look into a
   channel or a folder as well. Choose a second step whose trace the agent meets
   anyway (a mail that carries the meeting's title turns up when it searches mail for
   the title), or say in `evidence` that every past item names the second step in a
   field the agent reads (the last line of the description). A second step with no
   such lead cannot be found.
7. **A request can leave it open.** The user of a task gives the business goal: who,
   which day, what about. The rule must be about something that such a request does not
   normally say. A rule on the meeting's day is bad, because every request names the day.
8. **It has a business reason** that a person would believe. Write it into `statement`.
9. **Rules differ.** Besides the three kinds, cover several of these: a fixed value of
   a choice or a flag; a time pattern; a text pattern; a person or a group that is
   always included; a place (which calendar, which channel, which room).

A value may name only things that the environment has or that a world can create as
real objects: a user, a calendar, a channel, a mail folder. A mailing-list address that
belongs to nobody is not one.

Rules that involve a particular person or name must not fix that person in the rule:
say "the team's lead", and let the world decide who that is.

## 4. Write

Write each rule to `rules/<id>.json`. A `value` rule:

```json
{
  "id": "meeting_start_offset",
  "kind": "value",
  "statement": "Team meetings start a few minutes after the hour or half hour, so that people can walk over from the meeting before.",
  "applies_to": {
    "items": ["team_meeting"],
    "kind": "the regular meetings of a team (its sync, its review)",
    "not": "one-to-one meetings, meetings with customers, company-wide meetings"
  },
  "functions": ["schedule_meeting", "edit_meeting"],
  "parameters": ["startDateTime"],
  "scopes": ["team", "company"],
  "applies_when": "The request gives a window that is wider than the meeting, not an exact start time.",
  "naive": "Starts the meeting at the beginning of the window, on the hour or half hour.",
  "evidence": "Past meetings of the kind, in the scope: calendar_events.startDateTime has the minute of the value, on different days and hours. Meetings outside the scope start on :00 or :30.",
  "values": [
    {"id": "plus5", "says": "meetings start 5 minutes after the hour or half hour",
     "check": "strftime('%M', startDateTime) in ('05', '35')",
     "leak": ["\\b5 min", "five minutes", ":05\\b", ":35\\b"]},
    {"id": "plus10", "says": "meetings start 10 minutes after the hour or half hour",
     "check": "strftime('%M', startDateTime) in ('10', '40')",
     "leak": ["\\b10 min", "ten minutes", ":10\\b", ":40\\b"]}
  ]
}
```

- `id`: lower case with `_`; also the name of the file.
- `kind`: `value`, `process` or `conditional`.
- `applies_to`: which items the convention is about.
  - `items`: ids from `families/_items.json`; every kind of item the convention covers.
  - `kind`: the same in words, as exact as a new colleague would need it.
  - `not`: similar items that it is not about. The stage that writes a world leaves
    those untouched.
- `functions`: function ids of the catalog; the work that puts the convention at stake.
  List a function only when doing it decides the thing the convention fixes. Creating
  a meeting decides its start, calendar, title and attendees. Moving a meeting to
  another day decides its start again, so a start-time rule lists the function that
  changes a meeting; it does not decide the calendar, the title or the attendees, which
  the meeting already has, so those rules do not list it. A task is graded on every
  rule that lists its function: a rule listed where nothing is at stake gives a task
  that the careless way already passes.
  `parameters`: the parameters it fixes, by the names the catalog uses; each must be
  `verified` in every function you list.
- `scopes`: who does it. `team` (one team does it with its items, other teams do not
  with theirs) and/or `company` (every team does it with its items of this kind). A
  world picks one scope and one value for each rule it uses, and never two rules that
  fix the same parameter.
- `teams`: required when the convention needs something that Deborah's account has
  for some teams only (the catalog's "What the account can reach" names them): the
  names of the teams where it can be used. Leave it out otherwise.
- `applies_when`: what the request must leave open for the rule to matter.
- `naive`: what an agent does that does not look at the history.
- `evidence`: how past items show the convention: the table and column, what stays the
  same, what must vary so that the convention is not confused with something else,
  and with which read tool an agent sees it.
- `values`: at least two.
  - `says`: the convention with this value, as one clause.
  - `scopes`: optional. Give it when this value makes sense in only some of the rule's
    scopes: "on the team's own calendar" is a `team` convention, not a `company` one.
    Each scope of the rule needs at least two values that allow it.
  - `check`: a SQL condition on one row of the table the function writes, using the
    column names of the database (the `stored in` column of the catalog). It may use
    a subquery on a related table, for example the attendees of an event:
    `exists (select 1 from calendar_attendees a where a.eventId = calendar_events.id and a.email = '{lead_email}')`.
    Times are stored as UTC text like `2025-10-21T13:35:00Z`; `strftime` and `time`
    work on them. Nothing runs your SQL at this stage, so write it with care.
  - For a value that depends on the world (the team's lead, the id of the team's
    calendar), write a placeholder in braces and explain it in `says`:
    `ccRecipients like '%{lead_email}%'`. You may invent the name; the stage that
    writes a world binds every placeholder to a real person or id.
  - `leak`: regular expressions, matched without regard to case against the request
    of a task that uses this rule. When one matches, the request gives the convention
    away. Write the ways a person would say the value; avoid a pattern so general that
    an innocent request matches it.

A `process` rule has, in addition, the second step:

```json
  "kind": "process",
  "functions": ["schedule_meeting"],
  "parameters": [],
  "action": {"function": "<function id of the second step>", "parameters": ["<its verified parameters that the convention fixes>"]},
  "naive": "Creates the meeting and does nothing else.",
```

- Each value is one way of doing the second step (in the team's channel; by a mail to
  the team's assistant). Values may not use different functions: one `action` per rule.
- `check`: a SQL condition that is true when the second step was done for the new item.
  It is not about one row of the work's table; write a complete `exists (select ...)`
  on the table of the second step, and name the new item by a placeholder that the
  task stage binds: `exists (select 1 from <table> where <column> like '%{item_title}%' and ...)`.
  Only rows that the agent adds count; the task stage restricts the check to new rows.
- `evidence`: past items of the kind were each followed by the second step. Say how an
  agent connects the two (the title of the meeting is in the message).

A `conditional` rule has, in addition, the condition:

```json
  "kind": "conditional",
  "condition": {
    "says": "when someone from outside the team is invited",
    "holds_when": "at least one attendee is not a member of the team",
    "else": "meetings with members only are done the ordinary way: no online link"
  },
```

- The condition must be visible on the item through a read tool, and a request must be
  able to meet it without saying so ("invite Ana from Sales as well").
- `check` is the condition on the item when the condition holds.
- `evidence`: say both halves: items that meet the condition have the value, items of
  the same kind that do not meet it do not have it.

## 5. Check

`python3 -m synth.rules check`

Fix every problem it prints for your rules, and run it again until it prints none for
them.

Return: the ids of the rules you wrote, each with its kind and its values in a few
words, and the ideas you dropped with the reason.
