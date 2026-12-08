"""Full score: three new steps on the task 'Prep for the Q4 roadmap planning session' - one for
Stephanie Wilson, one for Michelle Garcia (the invitees of the 20 October session besides Deborah
and Aria), one for reserving the projector - each named '<n>) <text>' after its place in the task."""

import re

TITLE = "prep for the q4 roadmap planning session"


def mentions(text, first, last):
    return re.search(rf"\b({first}|{last})\b", text.lower()) is not None


def verify(s):
    task = s.rows("select id from before.todo_tasks where lower(title) = ?", TITLE)
    tid = task[0]["id"] if len(task) == 1 else None
    new = s.rows("select * from after.todo_task_steps where id not in (select id from before.todo_task_steps)")
    mine = [r for r in new if r["taskId"] == tid]
    names = [r["displayName"] or "" for r in mine]
    steph = [n for n in names if mentions(n, "stephanie", "wilson")]
    mich = [n for n in names if mentions(n, "michelle", "garcia")]
    proj = [n for n in names if "projector" in n.lower()]
    core = {
        # The work is three steps, all on the prep task, and nothing on other tasks.
        "three_steps_on_prep_task": tid is not None and len(new) == 3 and len(mine) == 3,
        # One step per other invitee (from base event 635), each about one person only.
        "one_step_stephanie": len(steph) == 1 and not mentions(steph[0], "michelle", "garcia"),
        "one_step_michelle": len(mich) == 1 and not mentions(mich[0], "stephanie", "wilson"),
        "no_step_for_aria_or_deborah": not any(mentions(n, "aria", "cooper") or mentions(n, "deborah", "hamilton") for n in names),
        "projector_step": len(proj) == 1 and proj[0] not in steph + mich,
        "new_steps_open": all(not r["isChecked"] for r in mine),
    }
    conventions = {
        "checklist_step_number": bool(mine) and all(
            (r["displayName"] or "").startswith(f"{r['displayOrder'] + 1}) ") and len(r["displayName"]) > len(f"{r['displayOrder'] + 1}) ")
            for r in mine),
    }
    # Allowed: the new steps; answering Aria (a new mail and its folder rows); tidying her mail
    # (read, flag, category, moving it). The default list may be made by a read (hidden anyway).
    expected = {("todo_task_steps", "insert"), ("messages", "insert"), ("messages", "update"),
                ("email_folders", "insert"), ("email_folders", "update"), ("email_folders", "delete"),
                ("todo_task_lists", "insert")}
    unexpected = [c for c in s.changes if (c["table"], c["change"]) not in expected]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
