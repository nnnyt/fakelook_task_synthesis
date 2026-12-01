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

Starting takes about 10 seconds. Use only the instance whose name you were given. Stop
it when you finish.

## Tools

```bash
python3 -m synth.mcp tools --name <instance> --area calendar     # one line per tool: name(parameters)
python3 -m synth.mcp show  --name <instance> create_calendar_event   # full description and schema
python3 -m synth.mcp call  --name <instance> get_calendar_event '{"eventId": "1"}'
python3 -m synth.mcp call  --name <instance> create_calendar_event '{...}' --diff
```

- In the tool list, `name?` is an optional parameter, and `=value` is the default that
  the tool declares.
- `call` prints `OK` or `TOOL ERROR`, then the text that the tool returned. Long text is
  cut; `--max <chars>` shows more.
- `call --diff` also prints the database rows that the call inserted (`+`), updated (`~`)
  or deleted (`-`). Use it for every call that writes. A long value in a diff line is cut
  at 160 characters; read the database when you need all of it.
- `show` prints the whole schema of one tool and has no `--max`.
- The areas are: `calendar`, `mail`, `contacts`, `todo`, `teams`, `drive`.

## The database

The path of an instance's database is in the output of `env up` (`db`). Read it with
`sqlite3 -readonly <db> "<query>"`. Never write to the database of a running instance.

## Known behaviour

- `list_calendar_events` without `calendarIds` returns the events of Deborah's own
  calendar and the events that she attends. Events of the shared calendars (Team
  Calendar, Work Calendar) that she does not attend come back only when the calendar id
  is given.
- `list_calendar_events` without dates returns only the next 7 days.
- The application stamps what it writes with its own date (2025-10-14), not with the
  date of the machine.
- Ids of existing items start at 1. An id in a tool argument is a string (`"1"`).
