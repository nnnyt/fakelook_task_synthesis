---
name: 2-propose-rules
description: Task synthesis, stage 2. From the function catalog, propose company conventions (rules) - each one a fixed way of setting a verified parameter that an agent can learn only from past items. Arguments - n=<number of new rules> [focus=<area or function>].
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
- `focus`: optional. An area (`calendar`, `mail`) or a function id of the catalog; write
  the rules there.

Run every command from the root of the repository.

## 1. Read

- `envs/fakelook/catalog.md`: every function of the environment and the parameters that
  were verified by experiment. Read the whole file, also the notes and the unexpected
  behaviour: they say what does not work.
- `families/*.json`: the kinds of task that later stages write. A rule is useful only
  when at least one family uses one of its functions.
- `python3 -m synth.rules list`: the rules that exist. Do not write a second rule for
  the same parameters.

## 2. What makes a good rule

1. **It is about `verified` parameters only.** A convention on a parameter that the
   solving agent cannot read from past items, or cannot set, cannot be followed.
2. **Every value differs from the naive way.** The naive way is what an agent does when
   it does not look at the history: it leaves the parameter out (so the application
   stores its default, see `stored default` in the catalog), or it takes the obvious
   choice (a meeting on the hour, a subject without a prefix). A value that the naive
   way produces is no convention: it would give points for nothing.
3. **Every value can be checked by a SQL condition** on the row that the agent writes.
   "Mails are polite" cannot be checked. "The subject starts with `[ENG]`" can.
4. **A request can leave it open.** The user of a task gives the business goal: who,
   which day, what about. The rule must be about something that such a request does not
   normally say. A rule on the meeting's day is bad, because every request names the day.
5. **It has a business reason** that a person would believe. Write it into `statement`.
6. **Rules differ in kind.** Do not write five rules that are all "a flag is on". Cover
   several of these kinds:
   - a fixed value of a choice or a flag (show as tentative, importance high);
   - a time pattern (start offset, length);
   - a text pattern (a subject prefix, a line in the description);
   - a person or a group that is always included (a lead in cc, a coordinator invited);
   - a place (which calendar, which room).

Rules that involve a particular person or name must not fix that person in the rule:
say "the team's lead", and let the world decide who that is.

## 3. Write

Write each rule to `rules/<id>.json`:

```json
{
  "id": "meeting_start_offset",
  "statement": "Team meetings start a few minutes after the hour or half hour, so that people can walk over from the meeting before.",
  "functions": ["schedule_meeting", "edit_meeting"],
  "parameters": ["startDateTime"],
  "scopes": ["team", "company"],
  "applies_when": "The request gives a window that is wider than the meeting, not an exact start time.",
  "naive": "Starts the meeting at the beginning of the window, on the hour or half hour.",
  "evidence": "Past meetings in the scope: calendar_events.startDateTime has the minute of the value, on different days and hours. Meetings outside the scope start on :00 or :30.",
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
- `functions`: function ids of the catalog where the convention applies. `parameters`:
  the parameters it fixes, by the names the catalog uses; each must be `verified` in
  every function you list.
- `scopes`: `team` (one team does it, other teams do not) and/or `company` (everyone
  does it). A world picks one scope and one value for each rule it uses, and never
  two rules that fix the same parameter.
- `applies_when`: what the request must leave open for the rule to matter.
- `naive`: what an agent does that does not look at the history.
- `evidence`: how past items show the convention: the table and column, what stays the
  same, what must vary so that the convention is not confused with something else.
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

## 4. Check

`python3 -m synth.rules check`

Fix every problem it prints for your rules, and run it again until it prints none for
them.

Return: the ids of the rules you wrote, each with its values in a few words, and the
ideas you dropped with the reason.
