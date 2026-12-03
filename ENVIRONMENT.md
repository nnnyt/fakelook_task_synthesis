# The environment

Fakelook is an office application: mail, calendar, contacts, to-do lists, team channels,
chats and a file drive. It runs in a container with its own SQLite database. The
database holds one company (124 users, 8 teams, about 6,800 mails and 825 calendar
events). The date inside the application is fixed at **2025-10-14**. The logged-in user
is **Deborah Hamilton** (`deborah.hamilton@cultivacore.com`, user id 24, Product team).

The solving agent works only through the MCP tools of the application (93 tools). The
authors of tasks (you) may also read the database.

Run every command from the root of this repository.

## Instances

An instance is one running copy of the application. Each one has its own database, so
what you change in one instance does not reach another.

```bash
python3 -m synth.env up --name <instance>      # start; prints the path of its database
python3 -m synth.env down --name <instance>    # stop and delete
python3 -m synth.env list
```

Starting takes about 10 seconds. Other agents work on the same machine: `list` shows
their instances too. Start instances only under names that begin with your world or
task id, and stop only those.

## Tools

```bash
python3 -m synth.mcp tools --name <instance> --area calendar     # one line per tool: name(parameters)
python3 -m synth.mcp show  --name <instance> create_calendar_event   # full description and schema
python3 -m synth.mcp call  --name <instance> get_calendar_event '{"eventId": "1"}'
python3 -m synth.mcp call  --name <instance> create_calendar_event '{...}' --diff
```

- In the tool list, `name?` is an optional parameter, and `=value` is the default that
  the tool declares.
- `call` prints `OK` or `TOOL ERROR` with the size of the result (`[65,801 characters,
  12 items]`), then the text that the tool returned. Long text is cut on your screen;
  `--max <chars>` shows more. The size is always that of the whole result.
- `call --diff` also prints the database rows that the call inserted (`+`), updated (`~`)
  or deleted (`-`). Use it for every call that writes. A long value in a diff line is cut
  at 160 characters; read the database when you need all of it.
- `show` prints the whole schema of one tool and has no `--max`.
- The areas are: `calendar`, `mail`, `contacts`, `todo`, `teams`, `drive`.

## The database

`env up` prints two paths: `db` is the database as it is now, and `baseline` is a copy
taken when the instance started. Read them with `sqlite3 -readonly <path> "<query>"`; `sqlite3 -readonly <path> ".schema calendar_events"` prints the columns of a table.
To learn what the company's data looks like, read `baseline`: it has none of your own
changes. Never write to the database of a running instance.

A mail is one row of `messages`. Which folder of which user it is in is in
`email_folders` (userId, emailId, folderId); `messages.parentFolderId` is empty for most
mails. Deborah's folders are the rows of `folders` with userId 24.

## Known behaviour

- `list_calendar_events` without `calendarIds` returns the events of Deborah's own
  calendar and the events that she attends. Events of the shared calendars (Team
  Calendar, Work Calendar) that she does not attend come back only when the calendar id
  is given.
- `list_calendar_events` without dates returns only the next 7 days.
- A solving agent sees at most 100,000 characters of one tool result; the rest is cut
  off. The calendar has no search: events are found only by listing a date range, in
  full, oldest first. One week is about 65,000 characters, so a listing of a month
  shows the agent its first ten days only. The catalog has the sizes for every read
  tool ("What reading costs").
- The application stamps what it writes with its own date (2025-10-14), not with the
  date of the machine.
- Ids of existing items start at 1. An id in a tool argument is a string (`"1"`).
- The mail tools hide every mail whose time is later than the application's clock. The
  clock starts at 2025-10-14T00:00:00Z when an instance starts and then runs.
- Opening a mail marks its whole conversation as read.
- Creating an event adds Deborah to its attendees (as the organizer, accepted), whether
  she is in `attendees` or not. A cancelled event keeps its row; its title gets the
  prefix `Canceled: `.
- Creating an event with attendees also writes an invitation mail: a new row in
  `messages` from Deborah with the subject `Meeting Invitation: <title>`. A check for
  "the one mail the agent sent" must leave it out. Updating an event
  writes no mail.
- `update_calendar_event` with `attendees` replaces the whole list, and removes the
  organizer's own row. With a new `startDateTime` it needs the new `endDateTime` too.
- `get_calendar_event` does not return `responseRequested`; `list_calendar_events` does.

## Runs

Everything that one generation run produces is in `runs/<run>/`: `worlds/`, `tasks/`,
a copy of the rules it used, and `run.json`. The current run is named in `runs/CURRENT`;
every program works on it. `python3 -m synth.sample status` prints the run and where
each world and task stands.

## Worlds

A **world** is the base database plus precedents that carry a set of conventions. It is
written as a patch, `runs/<run>/worlds/<world>/patch.py`, that runs on a copy of the base database
before an instance starts:

```python
def apply(w):
    w.shift_events("title = 'Engineering Sync'", minutes=5)
    w.rewrite("calendar_events", "title = 'Engineering Sync'", responseRequested=0)
    w.add_event("Engineering Sync", "2025-09-30 14:05", "2025-09-30 14:35",
                attendees=["donna.ford@cultivacore.com"], location="Room 4")
    w.add_mail("donna.ford@cultivacore.com", "[ENG] Weekly update", "Hi all, ...", "2025-10-06 09:12")
```

A task may add `runs/<run>/tasks/<task>/setup.py` with the same `apply(w)`; it runs after the
world's patch. Its `apply` returns the ids of the items it made, by name
(`return {"request": mail_id}`); a task's solutions refer to them as `$request`.

`w` has these methods (`python3 -c "import synth.world as m; help(m.World)"` prints all
of them with their arguments):

| Method | What it does |
| --- | --- |
| `w.q(sql, *params)` | rows of a query, as dicts |
| `w.person(email)`, `w.team(name)` | an existing user; the members of a team |
| `w.rewrite(table, where, params=(...), **columns)` | change columns of existing rows (`where` may use `?` with `params`); fails when no row matches |
| `w.shift_events(where, minutes)` | move start and end of existing events |
| `w.run(sql, *params)` | any other statement |
| `w.add_event(title, start, end, attendees=[...], organizer=..., calendar_id=1, **columns)` | a new event with attendee rows; Deborah attends unless `include_me=False`. Unless you pass them, it stores what most base events have: `showAs='busy'`, `responseRequested=1`, `reminderMinutes=15`, `isOnlineMeeting=1`. The tools return `bodyHtml` as the event's body; pass it when the text has several lines |
| `w.set_attendees(event_id, [...])` | replace the attendees of an event |
| `w.add_mail(sender, subject, body, received, to=[...], cc=[...], folder="Inbox", conversation=None)` | a mail in one of Deborah's folders; `received` must be before 2025-10-14 |
| `w.add_channel_message(team, channel, sender, text, when)` | a message in a team channel |
| `w.add_calendar(name)` | a new calendar |

Times are UTC, written `"2025-09-30 14:05"`. A patch must give the same result every
time it runs: no random numbers, no current time.

```bash
python3 -m synth.world build --world <world> [--task <task>]     # run the patches; prints what they did; the last line is the path of the result
python3 -m synth.env up --name <instance> --seed <that path>     # start an instance from it (the built file is moved into the instance; build again for another instance)
python3 -m synth.world check --world <world>                     # build, start, run the probes of evidence.json, stop
```

## Grading

A task is graded from two snapshots of the database: `before` (the instance's baseline)
and `after`. `runs/<run>/tasks/<task>/rubric.json` holds SQL checks over the tables `before.<table>`
and `after.<table>`. `python3 -m synth.accept --task <task>` runs a task's solutions on
fresh instances and grades them. It takes two to five minutes: give the command a
timeout of 10 minutes.

The grader ignores the application's own log tables, the read marks of mails, the
counters of mail folders, and the default to-do list that the application creates the
first time the to-do lists are read. Do not list those in `allowed_changes`.

Creating a calendar event with attendees and sending a mail both insert rows into
`messages` and `email_folders`; a task that does either lists both tables as `insert`.
