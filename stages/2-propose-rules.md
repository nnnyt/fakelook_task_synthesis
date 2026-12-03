---
name: 2-propose-rules
description: Task synthesis, stage 2. For one area of the environment, propose company conventions (rules) - each one a fixed way of doing a kind of work that an agent can learn only from past items. Arguments - area=<area> set=<rule set> n=<number of rules>.
---

# Propose conventions for one area

A **convention** is something a company, a team or a person always does in the same way,
without anyone writing it down: "our meetings start five minutes past", "status mails
always copy the team lead", "she files every contract under the client's folder". A new
colleague learns it by looking at what was done before. Later stages write tasks where
the user asks for a piece of work and says nothing about the convention; the solving
agent must find it in the history and follow it.

You write rules. A **rule** is a kind of convention with at least two **values**: two
companies that do the same thing in two different ways. Nobody gives you a list of
tasks or of kinds of item. You have the area's functions and data; think of the work
that people do there, and of what a company could have a fixed way for.

**Arguments** (`key=value`):

- `area`: the area whose work your rules are about.
- `set`: the rule set you write into, `rules/<set>/`.
- `n`: how many rules to write.

Run every command from the root of the repository.

## 1. Read

- `envs/fakelook/catalog/<area>.json`: everything stage 1 found in your area by
  experiment. Read the whole file: the functions and the status of each parameter, what
  the existing data holds (`existing`), what reading costs (`reading`), what the account
  can reach (`access`), how items are stored (`items`), the notes and the unexpected
  behaviour.
- `envs/fakelook/catalog.md`: the same for all areas, shorter. Read the other areas for
  what a second step could be (section 2, `process`).
- `python3 -m synth.rules list --set <set>`: the rules the set has already. Do not write
  a second rule that decides the same parameters of the same function.
- `ENVIRONMENT.md`, when you want to look at the data yourself (start an instance and
  read its `baseline`). Look: what the company's items are like tells you which
  conventions are believable here.

## 2. Three kinds of rule

- **`value`**: a parameter of the work itself always has the same value or pattern.
  "Team meetings are shown as tentative." "The weekly update has the lead in cc."
- **`process`**: the work is always followed by a second step with another function,
  of this area or another. "After a team meeting is put on the calendar, it is
  announced in the team's channel." A task asks for the work only; the second step is
  the convention.
- **`conditional`**: a value convention that holds only under a condition that can be
  seen on the item. "When someone from outside the team is invited, the meeting is
  held online." Items that do not meet the condition are done the ordinary way.

Write a mix: of n rules at least one fifth `process` and one fifth `conditional`, when
the catalog allows it.

## 3. What makes a good rule

1. **It says which items it is about.** A convention belongs to a kind of item, not to
   a table: "the weekly update mail of a team", "tasks that come out of a customer
   mail". A convention may be about every item of a table; then say that. The statement
   must be believable.
2. **It is about `verified` parameters only.** A convention on a parameter that the
   solving agent cannot read from past items, or cannot set, cannot be followed. For a
   process rule this holds for the parameters of the second step too.
3. **Every value differs from the naive way.** The naive way is what an agent does when
   it does not look at the history: it leaves the parameter out (the application stores
   its default, `stored_default` in the catalog), takes the obvious choice, or does no
   second step. A value that the naive way produces gives points for nothing.
4. **Every value can be checked** by a SQL condition on the database. "Mails are
   polite" cannot be checked. "The subject starts with `[ENG]`" can.
5. **An agent that looks will see it.** The solving agent has the tools and nothing
   else, and one result is cut off after 100,000 characters. Read `reading` and
   `access` for every tool your rule depends on. Precedents that sit behind the newest
   50 messages of a busy channel cannot be seen. A convention that shows only when
   each of 20 items is opened one by one is a poor rule. A convention about a place
   that the account reaches for some teams only needs `teams` (section 4).
6. **A second step needs a lead.** For a `process` rule: the agent looks at past items
   of the work because it was asked for that work; nothing tells it to look somewhere
   else as well. Choose a second step whose trace the agent meets anyway, or say in
   `evidence` that every past item names the second step in a field the agent reads.
7. **A request can leave it open.** The user of a task gives the business goal: who,
   which day, what about. The rule must be about something such a request does not
   normally say.
8. **It has a business reason** that a person would believe. Write it into `statement`.
9. **The rules differ from each other**: in the function, in the kind of item, and in
   what they fix (a choice or a flag; a time pattern; a text pattern; a person or group
   that is always included; a place such as a folder, a list or a channel; an order of
   steps).

A value may name only things that the environment has or that a world can create as
real objects (a user, a calendar, a channel, a folder). Do not fix a particular person
in a rule: say "the team's lead", and let the world decide who that is.

## 4. Write

Write each rule to `rules/<set>/<id>.json`. A `value` rule:

```json
{
  "id": "meeting_start_offset",
  "area": "calendar",
  "kind": "value",
  "statement": "Team meetings start a few minutes after the hour or half hour, so that people can walk over from the meeting before.",
  "applies_to": {
    "kind": "the regular meetings of a team (its sync, its review)",
    "not": "one-to-one meetings, meetings with customers, company-wide meetings"
  },
  "functions": ["schedule_meeting", "edit_meeting"],
  "parameters": ["startDateTime"],
  "scopes": ["team", "company"],
  "applies_when": "The request gives a window that is wider than the meeting, not an exact start time.",
  "naive": "Starts the meeting at the beginning of the window, on the hour or half hour.",
  "evidence": "Past meetings of the kind, in the scope: calendar_events.startDateTime has the minute of the value, on different days and hours. Meetings outside the scope start on :00 or :30. list_calendar_events returns start.dateTime.",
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

- `id`: lower case with `_`; also the name of the file. `area`: your area.
- `applies_to`: which items the convention is about. `kind`: in words, as exact as a
  new colleague would need it. `not`: similar items that it is not about; the stage
  that writes a world leaves those untouched.
- `functions`: function ids of **your area's** catalog: the work that puts the
  convention at stake. List a function only when doing it decides the thing the
  convention fixes. Creating a meeting decides its start, its title and its attendees.
  Moving a meeting decides its start again, so a start-time rule lists that function
  too; it does not decide the title, which the meeting already has, so a title rule
  does not list it. A task is graded on every rule that lists its function: a rule
  listed where nothing is at stake gives a task that the careless way already passes.
- `parameters`: the parameters it fixes, by the names the catalog uses; each must be
  `verified` in every function you list.
- `scopes`: who does it; one or more of
  - `team`: one team does it with its items of the kind, other teams do not;
  - `company`: every team does it with its items of the kind;
  - `user`: it is the logged-in user's own way with her own items (her to-do list, her
    contacts, her files). Use it where items belong to one person, not to a team.

  A world picks one scope and one value for each rule it uses.
- `teams`: required when the convention needs something that the account has for some
  teams only (`access` names them): the teams where it can be used. Leave it out
  otherwise.
- `applies_when`: what the request must leave open for the rule to matter.
- `naive`: what an agent does that does not look at the history.
- `evidence`: how past items show the convention: the table and column, what stays the
  same, what must vary so that the convention is not confused with something else, and
  with which read tool an agent sees it.
- `values`: at least two.
  - `says`: the convention with this value, as one clause.
  - `scopes`: optional; give it when this value makes sense in only some of the rule's
    scopes. Each scope of the rule needs at least one value that allows it.
  - `check`: a SQL condition on one row of the table the function writes, with the
    column names of the database (`db` in the catalog). It may use a subquery on a
    related table. Look at how the column stores values before you write it. Nothing
    runs your SQL at this stage, so write it with care; the stage that writes a task
    turns it into the task's grader.
  - For a value that depends on the world (the team's lead, the id of the team's
    folder), write a placeholder in braces and explain it in `says`:
    `ccRecipients like '%{lead_email}%'`. The stage that writes a world binds every
    placeholder to a real person or id.
  - `leak`: regular expressions, matched without regard to case against the request of
    a task. When one matches, the request gives the convention away. Write the ways a
    person would say the value; avoid a pattern so general that an innocent request
    matches it. The patterns of all values of a rule are used together: a request may
    not hint at any of them.

A `process` rule has, in addition, the second step:

```json
  "kind": "process",
  "functions": ["schedule_meeting"],
  "parameters": [],
  "action": {"function": "<function id of the second step, of any area>", "parameters": ["<its verified parameters that the convention fixes>"]},
  "naive": "Creates the meeting and does nothing else.",
```

- Each value is one way of doing the second step. Values may not use different
  functions: one `action` per rule.
- `check`: a SQL condition that is true when the second step was done for the new item.
  Write a complete `exists (select ...)` on the table of the second step, and name the
  new item by a placeholder that the task stage binds:
  `exists (select 1 from <table> where <column> like '%{item_title}%' and ...)`.
- `evidence`: past items of the kind were each followed by the second step. Say how an
  agent gets from the item to the second step (the lead).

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
  the same kind that do not meet it do not.

## 5. Check

`python3 -m synth.rules check --set <set> --area <area>`

Fix every problem it prints and run it again until it prints none.

Return: the ids of the rules you wrote, each with its kind and its values in a few
words, and the ideas you dropped with the reason.
