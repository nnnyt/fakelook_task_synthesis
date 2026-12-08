"""The task 'Prep: Final Go-to-Market Review Before Product Launch' has two new open steps, one about the pricing tiers for Lisa and one about the widget in the demo environment (Karen), each named '<position>) <text>'."""
import re

TITLE = "prep: final go-to-market review before product launch"


def norm(text):
    return " ".join((text or "").lower().split())


def verify(s):
    # The task of the request, found in `before` by its title: the prep task of the review of 21 October.
    found = [t for t in s.rows("select * from before.todo_tasks") if norm(t["title"]) == TITLE]
    target = found[0] if len(found) == 1 else None
    new = s.rows("select * from after.todo_task_steps where id not in (select id from before.todo_task_steps) order by displayOrder, id")
    mine = [x for x in new if target and x["taskId"] == target["id"]]
    pricing = [x for x in mine if re.search(r"pric|tier", x["displayName"], re.I)]
    demo = [x for x in mine if re.search(r"demo|widget|karen", x["displayName"], re.I)]
    core = {
        "task_found": target is not None,
        "two_steps_added": len(mine) == 2,
        "pricing_step": len(pricing) >= 1,
        "demo_step": len(demo) >= 1 and len({x["id"] for x in pricing + demo}) >= 2,
        "steps_open": bool(mine) and all(not x["isChecked"] for x in mine),
    }
    # check: displayName like (displayOrder + 1) || ') _%'
    conventions = {
        "checklist_step_number": bool(mine) and all(
            re.match(r"%d\) \S" % (x["displayOrder"] + 1), x["displayName"]) for x in mine),
    }

    # Allowed: the new steps of the task; mail that the assistant writes or tidies (an answer to Lisa,
    # a flag, a folder), with the rows that go with it.
    def expected(ch):
        t, kind = ch["table"], ch["change"]
        where = ch.get("row") or ch.get("key") or {}
        if t == "todo_task_steps":
            return kind == "insert" and target is not None and where.get("taskId") == target["id"] and len(mine) <= 2
        if t in ("messages", "email_folders"):
            return kind in ("insert", "update")
        if t == "folders":
            return kind in ("insert", "update")
        return False

    unexpected = [ch for ch in s.changes if not expected(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
