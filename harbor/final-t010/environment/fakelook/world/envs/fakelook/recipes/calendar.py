"""Recipes of the calendar area: past items, written the way the application stores them."""
import datetime
import json

_STATUS = ("accepted", "declined", "tentative", "needsAction")
_SHOW_AS = ("free", "tentative", "busy", "oof", "workingElsewhere")
_IMPORTANCE = ("low", "normal", "high")
_DAYS = ("sunday", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday")
_PATTERN = {"daily": "daily", "weekly": "weekly", "monthly": "absoluteMonthly", "yearly": "absoluteYearly"}


def _calendar_id(w, calendar):
    rows = w.q("select id, name, isDefault from calendars order by id")
    if calendar is None:
        return [r["id"] for r in rows if r["isDefault"]][0]
    hit = [r["id"] for r in rows if r["name"] == calendar]
    if len(hit) != 1:
        raise ValueError(f"no calendar named {calendar!r}; the calendars are {[r['name'] for r in rows]}")
    return hit[0]


def _display_name(w, email):
    rows = w.q("select displayName from users where lower(email) = lower(?)", email)
    return rows[0]["displayName"] if rows else email


def add_event(w, title, start, end, attendees=(), organizer=None, calendar=None, responses=None,
              optional=(), recurrence=None, created=None, **columns):
    """A calendar event (a meeting), past or coming, with its attendee rows.

    Writes one row to calendar_events, one row to calendar_attendees for the organizer and
    for each attendee, and one row to recurrence_rules when `recurrence` is given. It does
    not write the invitation mail that create_calendar_event sends (that is the mail area).

    title: the subject. start, end: UTC, '2025-09-30 14:05'; end must be after start.
    attendees: mail addresses; a person outside the company is allowed (the name is then
    the address). organizer: a mail address of an existing user; the default is the
    logged-in user. The organizer gets an attendee row with the status 'accepted', as the
    application writes it.
    calendar: the name of a calendar ('Calendar', 'Team Calendar', 'Work Calendar'); the
    default is the default calendar 'Calendar'.
    responses: {address: 'accepted' | 'declined' | 'tentative' | 'needsAction'} for the
    attendees; the default is 'needsAction'. optional: the addresses whose attendee type
    is 'optional' (the others are 'required').
    recurrence: {'type': 'daily' | 'weekly' | 'monthly' | 'yearly', 'interval': 1,
    'daysOfWeek': ['monday'], 'endDate': '2025-12-19'}; interval, daysOfWeek (weekly only)
    and endDate may be left out. The series starts on the day of `start`.
    created: createdDateTime and lastModifiedDateTime; the default is three days before
    start, and not later than the application's date.
    columns: any other column of calendar_events, with the value as the database holds it:
    location='Room 4', description='plain text', bodyHtml='<p>text</p>' (the default is
    the description), importance ('low', 'normal', 'high'), showAs ('free', 'tentative',
    'busy', 'oof', 'workingElsewhere'), isAllDay, isOnlineMeeting (1 = online, the tool's
    default; 0 = in person), reminderMinutes, responseRequested, isAllowForwarding,
    categories (a list of category names, or the JSON text).

    Visible: get_calendar_event shows any event by its id. list_calendar_events without
    calendarIds shows the event when it is on the default calendar 'Calendar' or when the
    logged-in user has an attendee row (the organizer has one); with calendarIds (the ids
    from list_calendars) it shows every event of those calendars, attended or not. The list returns events whose time overlaps the range that was
    asked. A recurring event is listed as one item for each occurrence, with the id
    '<id>_<date>'.

    Returns the event id.
    """
    start, end = w.iso(start), w.iso(end)
    if end <= start:
        raise ValueError(f"end {end} is not after start {start}; the application refuses such an event")
    cal = _calendar_id(w, calendar)
    organizer = organizer or w.me["email"]
    org = w.q("select email, displayName from users where lower(email) = lower(?)", organizer)
    if not org:
        near = [r["email"] for r in w.q("select email from users where email like ? limit 5", organizer[:3] + "%")]
        raise ValueError(f"organizer {organizer!r} is not a user of the company; users are mail addresses such as {near or [w.me['email']]}")
    org = org[0]
    attendees = [a for a in attendees if a.lower() != org["email"].lower()]
    for a in attendees:
        if "@" not in a:
            raise ValueError(f"attendee {a!r} is not a mail address; give addresses such as {w.me['email']}")
    responses = dict(responses or {})
    unknown = [a for a in list(responses) + list(optional) if a not in attendees]
    if unknown:
        raise ValueError(f"responses/optional name {unknown}, who are not in attendees {list(attendees)}")
    for a, s in responses.items():
        if s not in _STATUS:
            raise ValueError(f"response {s!r} of {a}: must be one of {_STATUS}")
    if columns.get("showAs", "busy") not in _SHOW_AS:
        raise ValueError(f"showAs {columns['showAs']!r}: must be one of {_SHOW_AS}")
    if columns.get("importance", "normal") not in _IMPORTANCE:
        raise ValueError(f"importance {columns['importance']!r}: must be one of {_IMPORTANCE}")
    if isinstance(columns.get("categories"), (list, tuple)):
        columns["categories"] = json.dumps(list(columns["categories"]))
    if "description" in columns and "bodyHtml" not in columns:
        columns["bodyHtml"] = columns["description"]

    created = w.iso(created) if created else min(w.shift(start, days=-3), w.iso(w.today))
    row = dict(
        calendarId=cal, title=title, startDateTime=start, endDateTime=end, isAllDay=0,
        organizer=json.dumps({"name": org["displayName"], "address": org["email"]}),
        importance="normal", sensitivity="normal", showAs="busy", isOnlineMeeting=1,
        reminderMinutes=15, responseRequested=0, allowNewTimeProposals=0, hideAttendees=0,
        isAllowForwarding=0, isRecurring=1 if recurrence else 0,
        createdDateTime=created, lastModifiedDateTime=created, changeKey=created,
    )
    row.update(columns)
    event_id = w.insert("calendar_events", **row)

    w.insert("calendar_attendees", eventId=event_id, name=org["displayName"], email=org["email"],
             type="required", status="accepted", responseDateTime=created)
    for a in attendees:
        w.insert("calendar_attendees", eventId=event_id, name=_display_name(w, a), email=a,
                 type="optional" if a in optional else "required",
                 status=responses.get(a, "needsAction"), responseDateTime=created)

    if recurrence:
        kind = recurrence.get("type", "daily")
        if kind not in _PATTERN:
            raise ValueError(f"recurrence type {kind!r}: must be one of {sorted(_PATTERN)}")
        extra = set(recurrence) - {"type", "interval", "daysOfWeek", "endDate"}
        if extra:
            raise ValueError(f"recurrence has unknown keys {sorted(extra)}; it takes type, interval, daysOfWeek, endDate")
        day = start[:10]
        pattern = {"interval": int(recurrence.get("interval", 1)), "type": _PATTERN[kind]}
        if kind == "weekly":
            default = _DAYS[(datetime.date.fromisoformat(day).weekday() + 1) % 7]
            days = list(recurrence.get("daysOfWeek") or [default])
            bad = [d for d in days if d not in _DAYS]
            if bad:
                raise ValueError(f"daysOfWeek {bad}: must be from {_DAYS}")
            pattern["daysOfWeek"] = days
        elif kind == "monthly":
            pattern["dayOfMonth"] = int(day[8:10])
        elif kind == "yearly":
            pattern["month"], pattern["dayOfMonth"] = int(day[5:7]), int(day[8:10])
        rng = {"startDate": day, "recurrenceTimeZone": "UTC"}
        if recurrence.get("endDate"):
            rng.update(type="endDate", endDate=w.iso(recurrence["endDate"])[:10])
        else:
            rng["type"] = "noEnd"
        w.insert("recurrence_rules", eventId=event_id, pattern=json.dumps(pattern), range=json.dumps(rng),
                 createdDateTime=created, lastModifiedDateTime=created)
    return event_id


def add_calendar(w, name, color="#0078d4", owner=None, created=None, **columns):
    """A calendar that events can be put on (then give its name to add_event).

    Writes one row to calendars, as create_calendar does. name: must not be the name of an
    existing calendar. color: a hex colour as the database holds it ('#7b1fa2'); the tools
    show it as a colour name (purple). owner: a mail address; the default is the logged-in
    user. created: createdDateTime and lastModifiedDateTime; the default is the
    application's date. columns: any other column of calendars (canEdit, isRemovable, ...).

    Visible: list_calendars shows every calendar, get_calendar shows it by its id.
    Returns the calendar id.
    """
    names = [r["name"] for r in w.q("select name from calendars order by id")]
    if name in names:
        raise ValueError(f"a calendar named {name!r} exists already; the calendars are {names}")
    if not (isinstance(color, str) and len(color) == 7 and color.startswith("#")):
        raise ValueError(f"color {color!r}: give a hex colour such as '#7b1fa2'")
    created = w.iso(created or w.today)
    row = dict(name=name, color=color, isDefault=0, canEdit=1, canShare=1, isRemovable=1, isHidden=0,
               owner=owner or w.me["email"], createdDateTime=created, lastModifiedDateTime=created, showAllEvents=0)
    row.update(columns)
    return w.insert("calendars", **row)
