"""The open task 'Activation check: Guided Walkthrough' is completed, and one new open task of that title with a recurrence is on the same list, due on 2025-10-21 (the day of completion plus one week)."""

TITLE = "activation check: guided walkthrough"
NEXT_DUE = "2025-10-21"


def norm(text):
    return " ".join((text or "").lower().split())


def verify(s):
    # The task of the request, found in `before` by what it is: the open one of the Guided Walkthrough routine.
    open_before = [t for t in s.rows("select * from before.todo_tasks where status = 0") if norm(t["title"]) == TITLE]
    target = open_before[0] if len(open_before) == 1 else None
    now = s.rows("select * from after.todo_tasks where id = ?", target["id"]) if target else []
    core = {
        "task_found": target is not None,
        "ticked_off": len(now) == 1 and now[0]["status"] == 1,
    }

    new = s.rows("select *, date(dueDateTime) as dueDay from after.todo_tasks where id not in (select id from before.todo_tasks)")
    same_title = [n for n in new if norm(n["title"]) == TITLE]
    follows = [n for n in same_title
               if target and n["listId"] == target["listId"] and n["status"] == 0 and n["recurrence"]
               and NEXT_DUE in ((n["dueDateTime"] or "")[:10], n["dueDay"])]
    conventions = {"recurring_task_next_occurrence": len(follows) > 0}

    # Allowed: any change to the task of the request itself; one new task of its title; mail the
    # assistant writes or tidies (a note to Isaac, a flag), with the folder rows that go with it.
    first_new = min((n["id"] for n in same_title), default=None)

    def expected(ch):
        t, kind = ch["table"], ch["change"]
        where = ch.get("row") or ch.get("key") or {}
        if t == "todo_tasks":
            if kind == "update":
                return target is not None and where.get("id") == target["id"]
            return kind == "insert" and where.get("id") == first_new
        if t in ("messages", "email_folders"):
            return kind in ("insert", "update")
        if t == "folders":
            return kind == "update"
        return False

    unexpected = [ch for ch in s.changes if not expected(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
