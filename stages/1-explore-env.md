---
name: 1-explore-env
description: Task synthesis, stage 1. Explore one area of the environment through its tools - find every function, every parameter of each function, and check by experiment which parameters can carry a company convention. Arguments - area=<area> name=<instance> [max_calls=<n>].
---

# Explore one area of the environment

Later stages write tasks about company conventions: "this team's meetings start five
minutes late", "status mails go to the project channel too". A convention is a fixed
way of setting one parameter of one function. A parameter can carry a convention only
when three things are true:

1. **Writable**: a tool accepts a value for it, and the application stores that value.
2. **Readable**: a tool shows the stored value of an existing item. The solving agent
   has only the tools; a value that no tool shows cannot be learned from past items.
3. **In the database**: the value is in a column that a grader can read.

Your job is to find, for one area, every function and every parameter, and to check
these three things by experiment. Do not take them from the tool descriptions: a
description says what a tool accepts, not what the application does with it.

**Arguments** (`key=value`):

- `area`: the area that you explore: `calendar`, `mail`, `contacts`, `todo`, `teams` or
  `drive`.
- `name`: the name of your instance. Start it yourself.
- `max_calls`: the largest number of `synth.mcp call` commands that you may run; every
  call counts, also one that fails. The default is 80. Do not stop while calls are left and a parameter is still `not-probed`.

Your output is `envs/fakelook/catalog/<area>.json`.

## 1. Read

- `ENVIRONMENT.md`: how to start an instance, call tools and read the database. Read the
  whole file.

## 2. List

1. `python3 -m synth.env up --name <name>`
2. `python3 -m synth.mcp tools --name <name> --area <area>`
3. Sort the tools of the area into three groups:
   - **write tools**: they create, change, send, move or delete something;
   - **read tools**: they list, get or search;
   - tools that you will not explore (for example a tool that only returns a fixed list
     of colours). You will list these under `skipped`, each with the reason.
4. A **function** is one thing that a user gets done with a write tool: schedule a
   meeting, reschedule it, cancel it, send a mail, reply, file a mail in a folder. Most
   write tools are one function. Run `synth.mcp show` for each write tool, to see the
   full description of its parameters.

## 3. Probe

For each function, in this order:

1. Find a read tool that returns one item in full (for a calendar event:
   `get_calendar_event`). Call it on an existing item, and note the names of the fields
   that it returns.
2. Call the write tool once with only the required parameters, with `--diff`. Note what
   the application stored for the parameters that you did not give: the default that it
   really stores may differ from the default that the tool declares. Note also every
   other row that the call wrote (an invitation mail, a change log): these are side
   effects.
3. Call the write tool again, with `--diff`, and give every optional parameter a value
   that differs from its default. One call can probe many parameters. When the call
   fails, remove parameters until it succeeds, and probe the removed ones one by one.
4. Read the new item back with the read tool.
5. For each parameter, compare three values: what you wrote, the column in the diff, and
   the field that the read tool returned. Give the parameter a status:
   - `verified`: the diff shows your value in a column, and a read tool returns it. Any
     read tool counts: when the tool that gets one item does not return the field, look
     in the tool that lists items, and record the tool that does return it.
   - `write-only`: the diff shows your value, but no read tool returns it.
   - `unusable`: the tool rejected the value, the application did not store it, or the
     application behaved the same with every value (a flag that changes nothing).
   - `not-probed`: your calls ran out.
6. When a function changes an existing item (update, move, cancel, reply), make the item
   yourself first, then change it. Check with the diff that the same row was updated,
   not a new one written.

Rules for probing:

- Write values that you can recognise: a subject like `PROBE-cal-07`, a reminder of 45.
- Use people that exist: take mail addresses from `list_contacts` or `search_people`.
- A parameter with choices (an enum): probe one choice that is not the default, and
  record every choice.
- A free text parameter (a subject, a body, a location) is writable and readable almost
  always. Probe it once, do not spend more calls on it.
- When the tool has a parameter that the read tool returns under another name, record
  the name that the read tool uses. For a field inside another field, write the path
  with dots: `recurrence.pattern.type`.
- A parameter that takes the id of another item (a calendar, a category, a folder):
  probe it with an id that exists. Try one id that does not exist too, and record
  under `behaviours` whether the tool rejects it.
- When a function is made of several tools (accept, decline and tentatively accept an
  invitation), list them all under `tools`, and list every parameter that any of them
  has. Do not invent a parameter that no tool has; say in `summary` what each tool does.
- When the read tool returns a field that no write tool can set (for example a field
  of each attendee), write it under `notes`: it is a possible convention that the tools
  cannot follow.
- Do not explore other areas. When a function of your area writes into another area
  (creating a meeting sends a mail), record it as a side effect and go on. You may
  call a read tool of another area once to read such a result back.
- When tools of one function differ in a parameter (one accepts `cc`, the other drops
  it), give the parameter the status of the tool where it works, and name the tool
  where it does not in `note`.

## 4. Look at the existing data

For every parameter that you marked `verified`, look at what the company's existing
items have in this column. Query the `baseline` database (`env up` printed its path):
it has none of your probes.

`sqlite3 -readonly <db> "select <column>, count(*) from <table> group by 1 order by 2 desc limit 8"`

Record the result in `existing`: the most common values with their counts. When the
data has a value that the tool does not offer, say so. For a
parameter with free text or a time, describe the pattern in one sentence instead (for
example "start minutes: 00 in 348 events, 30 in 218, 15 in 122, 45 in 119").

## 5. Measure what reading costs

A solving agent learns a convention by reading past items, and one tool result is cut
off for it after 100,000 characters. So later stages must know what each read tool of
the area costs. For every read tool that you put under `read_with`:

1. Call it the way an agent would look for past items of one kind (the meetings of the
   last week, the mails with a word in the subject). `synth.mcp call` prints the size of
   the whole result and the number of items.
2. Note by what the tool can find items (a text query, a date range, a sender, a
   folder, only an id), whether it has a limit or pages, and how a larger request grows
   (try a range or a limit four times as large).
3. Note the verified fields that this tool does **not** return although the item has
   them (a list of mails without the cc line): an agent must open each item to see them.
4. Note the order in which a list returns its items (oldest first, newest first), and
   which end is lost when a result is cut off or limited. Ask for a long range and
   compare the first and the last item.
5. Note what Deborah's account cannot reach at all, **by name**: the teams whose
   channels she can read and write and those she cannot, calendars or folders that are
   closed to her. Later stages choose teams and places by name, not by id.

These calls count toward `max_calls`; five to eight are enough for an area.

## 6. Write the catalog

Write `envs/fakelook/catalog/<area>.json` in this form:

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
  "skipped": [{"tool": "get_calendar_colors", "why": "returns a fixed list"}],
  "behaviours": ["update_calendar_event with only a new start keeps the old end, so the event can end before it starts"]
}
```

- `id`: a short name for what the user gets done, in words of the business, not the name
  of the tool.
- `tools`: the write tools of this function. `read_with`: the read tools that show its
  result.
- `parameters`: every parameter of the write tools, also the required ones.
  - `default`: the default that the tool declares; leave it out when there is none.
  - `stored_default`: what the application stored when you did not give the parameter.
  - `probe`: what you wrote, what the diff showed, what the read tool returned. Write
    only what you saw.
  - `read` and `db`: required for `verified`. `note`: required for `write-only` and
    `unusable`, it says what went wrong.
- `reading`: one entry for every tool in a `read_with` list. `order`: the order of the
  items and which end a cut keeps. `item_chars`: the size of one item in this tool's
  result, a number. `typical`: the calls you made, with items
  and characters. `not_returned`: verified fields that this tool leaves out.
- `skipped`: every tool of the area that is in no `tools` list and no `read_with` list,
  with the reason.
- `access`: what Deborah's account can and cannot reach in this area, by name
  (`{"can": ["channels of the teams Product and All Company"], "cannot": ["channels of the teams Engineering, Sales, ..."]}`).
  Write `{"can": ["everything in this area"], "cannot": []}` when you found no limit.
- `behaviours`: everything the application did that a reader of the tool descriptions
  would not expect. For each one, say what you did and what happened.

## 7. Check and stop

1. `python3 -m synth.catalog check --name <name> --area <area> --max-calls <max_calls>`
   Fix every problem that it prints, and run it again until it prints none. When a
   problem asks for a probe that you did not run, run the probe; do not fill the field
   from the tool description.
2. `python3 -m synth.env down --name <name>`

Return: the number of functions, the number of parameters of each status, what
reading costs in this area, and the behaviours that you found.

Write only what happened.
