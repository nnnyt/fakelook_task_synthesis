"""Recipes of the todo area: lists, tasks and steps, written the way the application stores them."""
import json

_RRULE = {
    "daily": "RRULE:FREQ=DAILY",
    "weekdays": "RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR",
    "weekly": "RRULE:FREQ=WEEKLY",
    "monthly": "RRULE:FREQ=MONTHLY",
    "yearly": "RRULE:FREQ=YEARLY",
}
_COLOURS = ["Blue category", "Green category", "Orange category", "Purple category", "Red category", "Yellow category"]


def _stamp(w, time):
    """'2025-09-30 14:05' -> '2025-09-30T14:05:00.000Z', the form of the application's own time stamps."""
    return w.iso(time)[:-1] + ".000Z"


def _user(w, owner):
    if owner is None:
        return w.me["id"]
    rows = w.q("select id from users where lower(email) = lower(?)", owner)
    if not rows:
        raise ValueError(f"no user with the mail address {owner!r}; the logged-in user is {w.me['email']}")
    return rows[0]["id"]


def _lists(w, user):
    return w.q("select id, displayName, wellknownListName from todo_task_lists where userId = ? order by id", user)


def _list(w, name, user, created):
    """The id of the user's list with this name. The default list 'Tasks' is made when it is missing,
    as the application does on first use."""
    lists = _lists(w, user)
    if name is None or name == "Tasks":
        default = [l for l in lists if l["wellknownListName"] == "defaultList"]
        if default:
            return default[0]["id"]
        if name is None or not [l for l in lists if l["displayName"] == "Tasks"]:
            return add_list(w, "Tasks", created=created, default=True, _user_id=user)
    found = [l for l in lists if l["displayName"] == name]
    if len(found) != 1:
        raise ValueError(f"{len(found)} to-do lists named {name!r} for this user; the lists are "
                         f"{[l['displayName'] for l in lists]}. Make one with add_list first")
    return found[0]["id"]


def add_list(w, name, owner=None, created="2025-09-01 08:00", default=False, _user_id=None, **columns):
    """A to-do list (one row in todo_task_lists), empty.

    name: the list's name as the tools show it (displayName). owner: the mail address of an
    existing user; the default is the logged-in user. created: UTC, '2025-09-01 08:00'.
    default: True makes it the user's default list (wellknownListName='defaultList'), the one the
    tools use when no listId is given and that cannot be deleted; a user has one at most, and its
    name is normally 'Tasks'. columns: any other column of todo_task_lists (isShared, isOwner).
    The tools show a list only when it is the logged-in user's (userId); there is no tool that
    reaches another user's list. Returns the list id.
    """
    user = _user_id or _user(w, owner)
    lists = _lists(w, user)
    if default and [l for l in lists if l["wellknownListName"] == "defaultList"]:
        raise ValueError("this user has a default list already")
    if not default and name in [l["displayName"] for l in lists]:
        raise ValueError(f"this user has a list named {name!r} already; the lists are {[l['displayName'] for l in lists]}")
    t = _stamp(w, created)
    row = dict(displayName=name, isOwner=1, isShared=0, userId=user, createdDateTime=t, lastModifiedDateTime=t)
    if default:
        row["wellknownListName"] = "defaultList"
    row.update(columns)
    return w.insert("todo_task_lists", **row)


def add_task(w, title, list="Tasks", owner=None, created="2025-10-01 09:00", due=None, completed=None,
             important=False, body=None, reminder=None, recurrence=None, categories=(), my_day=None,
             steps=(), **columns):
    """A to-do task (one row in todo_tasks), with its steps (rows in todo_task_steps).

    list: the name of a list of the owner; 'Tasks' is the default list and is made when the owner
    has none; any other list must exist (add_list). owner: the mail address of an existing user;
    the default is the logged-in user. created: UTC, '2025-10-01 09:00'. due: UTC time
    '2025-10-03 17:00' (stored as '2025-10-03T17:00:00Z'), or None. completed: the UTC time at which
    it was completed (sets status=1 and completedDateTime), or None for an open task (status=0).
    important: True stores importance=1 (the tools show 'high'). body: text. reminder: UTC time;
    sets isReminderOn=1. recurrence: daily, weekdays, weekly, monthly or yearly. categories: names
    out of 'Blue category', 'Green category', 'Orange category', 'Purple category', 'Red category',
    'Yellow category'. my_day: a date '2025-10-14'; adds the category 'myDay:<date>' that puts the
    task on the My Day smart list of that date. steps: step names, or (name, checked) pairs, in
    order. columns: any other column of todo_tasks (lastModifiedDateTime, bodyContentType).
    The tools show the task when its list is the logged-in user's: list_todo_tasks with the list's
    id (without an id only the default list), get_todo_list, and the smart lists (important: all
    important tasks; planned: all tasks with a due time; myday: due on the application's date or
    marked for it). Completed tasks are shown too. Returns the task id.
    """
    user = _user(w, owner)
    list_id = _list(w, list, user, created)
    if recurrence is not None and recurrence not in _RRULE:
        raise ValueError(f"recurrence {recurrence!r}: the choices are {sorted(_RRULE)}")
    cats = [c for c in categories]
    bad = [c for c in cats if c not in _COLOURS and not c.startswith("myDay:")]
    if bad:
        raise ValueError(f"categories {bad}: the application accepts only {_COLOURS} and 'myDay:YYYY-MM-DD'")
    if my_day:
        cats.append(f"myDay:{w.iso(my_day)[:10]}")
    t = _stamp(w, created)
    done = _stamp(w, completed) if completed else None
    row = dict(listId=list_id, title=title, body=body, bodyContentType="text", importance=1 if important else 0,
               status=1 if done else 0, isReminderOn=1 if reminder else 0,
               reminderDateTime=w.iso(reminder) if reminder else None,
               dueDateTime=w.iso(due) if due else None, completedDateTime=done,
               recurrence=json.dumps(_RRULE[recurrence]) if recurrence else None,
               categories=json.dumps(cats, separators=(",", ":")) if cats else None,
               createdDateTime=t, lastModifiedDateTime=done or t)
    row.update(columns)
    task_id = w.insert("todo_tasks", **row)
    for step in steps:
        name, checked = (step, False) if isinstance(step, str) else step
        add_step(w, task_id, name, checked=checked, created=created)
    return task_id


def add_step(w, task_id, name, checked=False, created="2025-10-01 09:00", **columns):
    """A step (checklist item) of a task: one row in todo_task_steps, after the task's other steps.

    task_id: the id that add_task returned. name: the step's text (displayName). checked: True for
    a step that is done (isChecked=1). created: UTC, '2025-10-01 09:00'. columns: any other column
    of todo_task_steps (displayOrder; the default is the next free number, starting at 0).
    The tools show the step when its task is in a list of the logged-in user: get_todo_task
    returns it under checklistItems, list_todo_steps lists it (both need the list id unless the
    task is in the default list), get_todo_step finds it by its id alone. Returns the step id.
    """
    if not w.q("select id from todo_tasks where id = ?", task_id):
        raise ValueError(f"no to-do task with id {task_id}; give the id that add_task returned")
    t = _stamp(w, created)
    order = w.one("select count(*) n from todo_task_steps where taskId = ?", task_id)["n"]
    row = dict(taskId=task_id, displayName=name, isChecked=1 if checked else 0, displayOrder=order,
               createdDateTime=t, lastModifiedDateTime=t)
    row.update(columns)
    return w.insert("todo_task_steps", **row)
