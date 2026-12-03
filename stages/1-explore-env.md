---
name: 1-explore-env
description: Task synthesis, stage 1. Explore one area of the environment by experiment - its functions and their parameters, what reading costs, what the account can reach, how items are stored - and write a tested recipe for putting a past item into the database. Arguments - area=<area> name=<instance> [max_calls=<n>].
---

# Explore one area of the environment

Later stages write tasks about company conventions: "this team's meetings start five
minutes late", "status mails go to the project channel too". Nobody states a convention;
it shows only in what was done before. To write such tasks, later stages must know four
things about each area of the environment, and none of them is in the tool descriptions:

1. **What can carry a convention**: which parameters of which functions the application
   really stores and shows again.
2. **What reading costs**: what a solving agent gets back when it looks at past items.
3. **How to write the past**: how an item is stored, so that a history can be put into
   the database and the tools show it.
4. **What the application writes by itself**, so that a grader does not blame the agent
   for it.

You find these for one area, by experiment, and write them down. This is done once for
an environment: the result does not depend on which rules or tasks are written later.

**Arguments** (`key=value`):

- `area`: the area that you explore (`ENVIRONMENT.md` lists the areas).
- `name`: the name of your instance. Start it yourself.
- `max_calls`: the largest number of `synth.mcp call` commands that you may run; every
  call counts, also one that fails. The default is 120. Do not stop while calls are
  left and a parameter is still `not-probed`.

You write two files: `envs/fakelook/catalog/<area>.json` and
`envs/fakelook/recipes/<area>.py`.

## 1. Read

`ENVIRONMENT.md`: how to start an instance, call tools, read the database and build a
world. Read the whole file.

## 2. List

1. `python3 -m synth.env up --name <name>`
2. `python3 -m synth.mcp tools --name <name> --area <area>`
3. Sort the tools of the area into three groups:
   - **write tools**: they create, change, send, move or delete something;
   - **read tools**: they list, get or search;
   - tools that you will not explore (a tool that only returns a fixed list). You list
     these under `skipped`, each with the reason.
4. A **function** is one thing that a user gets done with a write tool: schedule a
   meeting, move it, cancel it, send a mail, file a mail in a folder. Most write tools
   are one function. Run `synth.mcp show` for each write tool.

## 3. Probe the parameters

A parameter can carry a convention only when it is **writable** (a tool accepts a value
and the application stores it), **readable** (a tool shows the stored value of an
existing item; the solving agent has only the tools) and **in the database** (a grader
reads it there).

For each function:

1. Find a read tool that returns one item in full. Call it on an existing item and note
   the fields it returns.
2. Call the write tool once with only the required parameters, with `--diff`. Note what
   the application stored for the parameters you did not give (the default it really
   stores may differ from the default the tool declares), and every other row the call
   wrote (a mail, a log entry): these are side effects.
3. Call the write tool again with `--diff`, and give every optional parameter a value
   that differs from its default. One call can probe many parameters. When the call
   fails, remove parameters until it succeeds, and probe the removed ones one by one.
4. Read the new item back with the read tool.
5. For each parameter compare what you wrote, the column in the diff, and the field the
   read tool returned. Give it a status:
   - `verified`: the diff shows your value in a column, and a read tool returns it. Any
     read tool counts; record the one that returns it.
   - `write-only`: the diff shows your value, but no read tool returns it.
   - `unusable`: the tool rejected the value, the application did not store it, or the
     application behaved the same with every value.
   - `not-probed`: your calls ran out.
6. When a function changes an existing item (update, move, cancel, reply), make the item
   yourself first, then change it, and check in the diff that the same row was updated.

Rules for probing:

- Write values that you can recognise: `PROBE-<area>-07`, a number like 45.
- Use people and items that exist; take them from a read tool.
- A parameter with choices: probe one choice that is not the default, record every
  choice.
- A free text parameter is writable and readable almost always. Probe it once.
- When the read tool returns a parameter under another name, record the read tool's
  name; for a field inside a field write the path with dots (`recurrence.pattern.type`).
- A parameter that takes the id of another item: probe it with an id that exists, and
  once with an id that does not; record under `behaviours` whether the tool rejects it.
- When a function is made of several tools, list them all under `tools` and list every
  parameter that any of them has. When they differ in a parameter, give it the status
  of the tool where it works and name the other in `note`.
- When the read tool returns a field that no write tool can set, write it under
  `notes`.
- Do not explore other areas. When a function writes into another area, record it as a
  side effect. You may call a read tool of another area once to read such a result.

For every `verified` parameter, look at what the company's existing items have in its
column, in the `baseline` database:

`sqlite3 -readonly <baseline> "select <column>, count(*) from <table> group by 1 order by 2 desc limit 8"`

Record it in `existing`: the most common values with their counts, or for free text and
times the pattern in one sentence.

## 4. Measure what reading costs

A solving agent learns a convention by reading past items, and one tool result is cut
off for it after 100,000 characters. For every read tool that shows the result of a
function:

1. Call it the way an agent would look for past items of one kind (the items of the
   last week, the items with a word in the title). `synth.mcp call` prints the size of
   the whole result and the number of items.
2. Note by what the tool finds items (a text query, a date range, a sender, a folder,
   only an id), whether it has a limit or pages, and how a larger request grows (try a
   range or a limit four times as large).
3. Note the order of a list (oldest first, newest first) and which end is lost when the
   result is cut off or limited: ask for a lot and compare the first and the last item.
4. Note the verified fields that this tool does **not** return although the item has
   them: an agent must open each item to see them.
5. Note what the account cannot reach at all, **by name**: the teams, folders, lists or
   drives that are open to it and those that are closed. Later stages choose places by
   name.

Call every read tool at least once with `--diff`: what a tool that only reads changes in
the database (a read mark, a counter, a default item made on first use) goes into
`ignore` (section 6).

## 5. Write the recipes

Later stages put a history into the database before an instance starts: forty past
meetings, sixty past mails. They do not know how your area stores an item. You do: you
saw the diff of every write tool. For **every kind of object** that a function of your
area makes (the `object` of the function: a calendar event, a mail, a channel message,
a folder), write a recipe in `envs/fakelook/recipes/<area>.py`:

```python
"""Recipes of the calendar area: past items, written the way the application stores them."""


def add_event(w, title, start, end, attendees=(), organizer=None, calendar=None, **columns):
    """A meeting, past or coming, with its attendee rows.

    start, end: UTC, '2025-09-30 14:05'. attendees, organizer: mail addresses of existing
    users; the organizer defaults to the logged-in user. calendar: the name of a calendar.
    columns: any column of calendar_events (showAs, importance, reminderMinutes, ...).
    The tools show the event to the logged-in user when she attends it or it is on one of
    her calendars. Returns the event id.
    """
    ...
    return event_id
```

- The first argument is `w` (`ENVIRONMENT.md` lists its methods). A recipe uses only
  `w` and the standard library, and writes only rows; it does not call tools.
- Write every row that the application writes when the tool makes such an item (the
  item, its children, the row that puts it into a folder or a list), with the columns
  as the application fills them. `w.insert(table, like=<id of an ordinary existing row>, ...)`
  copies a real row and changes what you give; it is the safest start for a table with
  many columns. Do not write the application's log rows.
- The item may be anyone's and at any time: take the author, the time and the place as
  arguments. A history is other people's work in past weeks, not only the logged-in
  user's work today.
- Arguments are in the words of a user (a mail address, the name of a folder or a
  channel), not database ids. Check them and raise `ValueError` with a message that
  says what exists, so that a wrong call fails with its reason.
- Give a `**columns` argument for the columns you do not name, so that a later stage
  can set any verified parameter.
- The docstring says what the recipe writes, what each argument is, **what makes the
  item visible through the tools** (whose calendar, which folder, before which time),
  and what it returns.
- A second recipe is welcome when the area needs one (a container such as a folder, a
  list or a channel that items go into). When an object cannot be written this way,
  give no recipe and say why in the catalog.

The check in section 7 tries every recipe: it runs the recipe with the `example` that
you give in the catalog on a copy of the base database, starts an instance from it, and
asks the tool you name whether the item is there (it does this last, when the catalog
itself has no problem left).

## 6. Write the catalog

`envs/fakelook/catalog/<area>.json`:

```json
{
  "area": "calendar",
  "functions": [
    {
      "id": "schedule_meeting",
      "summary": "Create a calendar event and invite people to it.",
      "tools": ["create_calendar_event"],
      "object": "calendar event",
      "read_with": ["get_calendar_event", "list_calendar_events"],
      "parameters": [
        {
          "name": "responseRequested",
          "type": "boolean",
          "choices": [true, false],
          "default": false,
          "stored_default": 0,
          "status": "verified",
          "probe": "wrote true; diff shows calendar_events.responseRequested=1; get_calendar_event returns responseRequested=true",
          "read": {"tool": "get_calendar_event", "field": "responseRequested"},
          "db": {"table": "calendar_events", "column": "responseRequested"},
          "existing": "1 in 818 events, 0 in 7",
          "note": ""
        }
      ],
      "side_effects": ["writes one row to messages: an invitation mail to each attendee"],
      "notes": ["each attendee has a type (required/optional) in calendar_attendees.type, but no tool sets it"]
    }
  ],
  "reading": [
    {
      "tool": "list_calendar_events",
      "finds_by": ["a date range", "calendar ids"],
      "limit": "none; returns every event in the range, in full",
      "order": "oldest first; a result that is cut off keeps the start of the range",
      "item_chars": 5000,
      "typical": "one week: 12 events, 65,000 characters; four weeks: 55 events, 320,000 characters",
      "not_returned": [],
      "note": "no text search: the meetings of one kind are found only by listing weeks"
    }
  ],
  "access": {"can": ["her own calendar and the shared calendars Team Calendar and Work Calendar"], "cannot": []},
  "items": [
    {
      "name": "calendar event",
      "tables": ["calendar_events", "calendar_attendees"],
      "recipe": "add_event",
      "example": {"title": "PROBE-recipe-1", "start": "2025-10-08 14:00", "end": "2025-10-08 14:30", "attendees": ["donna.ford@cultivacore.com"]},
      "seen": {"tool": "list_calendar_events", "arguments": {"startDateTime": "2025-10-08T00:00:00Z", "endDateTime": "2025-10-09T00:00:00Z"}, "contains": "PROBE-recipe-1"},
      "visible_when": "the logged-in user attends it, or it is on one of her calendars"
    }
  ],
  "ignore": [
    {"table": "calendar_event_changes", "change": "any", "why": "the application's change log; written on every create and update"}
  ],
  "skipped": [{"tool": "get_calendar_colors", "why": "returns a fixed list"}],
  "behaviours": ["update_calendar_event with only a new start keeps the old end, so the event can end before it starts"]
}
```

- `functions`
  - `id`: a short name for what the user gets done, in words of the business.
  - `tools`: the write tools of the function. `read_with`: the read tools that show its
    result. `object`: the kind of thing it makes or changes.
  - `parameters`: every parameter of the write tools, also the required ones.
    `default`: what the tool declares (leave out when none). `stored_default`: what the
    application stored when you did not give it. `probe`: what you wrote, what the diff
    showed, what the read tool returned. `read` and `db` are required for `verified`;
    `note` is required for `write-only` and `unusable`.
- `reading`: one entry for every tool in a `read_with` list. `item_chars`: the size of
  one item in this tool's result, a number. `typical`: the calls you made, with items
  and characters.
- `access`: what the account can and cannot reach in this area, by name. Write
  `{"can": ["everything in this area"], "cannot": []}` when you found no limit.
- `items`: one entry for every `object` of your functions.
  - `tables`: the tables that hold such an item.
  - `recipe`: the name of its function in `recipes/<area>.py`, or `null` with `why`.
  - `example`: arguments for one call of the recipe. `seen`: a call of a read tool that
    must show the result, and a text (`contains`) that the result must then contain.
    Write `"$id"` in the arguments where the tool needs the id that the recipe returned.
    Make the example a past item of somebody other than the logged-in user where the
    area has such items: that is what a history is made of.
  - `visible_when`: what must be true of a stored item for the account's tools to show
    it.
- `ignore`: what the application writes by itself and a grader must not count as the
  agent's doing: its log tables (`change`: `any`), and columns that change when an item
  is only read (`change`: `update` with `columns`), a default item that appears on first
  use (`change`: `insert`). Each with `why`. Do not list what a write tool does as its
  purpose or side effect (an invitation mail is the agent's doing).
- `skipped`: every tool of the area that is in no `tools` and no `read_with` list.
- `behaviours`: everything the application did that a reader of the tool descriptions
  would not expect. Say what you did and what happened.

## 7. Check and stop

1. `python3 -m synth.catalog check --name <name> --area <area> --max-calls <max_calls>`
   Give it a timeout of 5 minutes: it tries the recipes on a second instance. Fix every
   problem it prints and run it again until it prints none. When a problem asks for a
   probe that you did not run, run the probe; do not fill the field from the tool
   description. When a recipe's item does not show, the recipe is wrong, not the check:
   compare the rows it wrote with the rows the tool writes.
2. `python3 -m synth.env down --name <name>`

Return: the number of functions and of parameters of each status, what reading costs in
this area, the recipes with what makes their items visible, the `ignore` list, and the
behaviours you found. Write only what happened.
