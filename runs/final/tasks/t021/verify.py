"""William Davis's mail '40 more seats' forwarded (sent) once to Luke Thompson and to Ethan Coleman and nobody else, and one new open task 'WF Luke: ...' without a due date on the list 'Someday'."""
import json
import re

ME = "deborah.hamilton@cultivacore.com"
LUKE = "luke.thompson@cultivacore.com"
KEEPER = "ethan.coleman@cultivacore.com"
ABOUT = re.compile(r"luke|quot|seat|pilot|pric|offer|cost|financial services|davis|william", re.I)


def addresses(text):
    try:
        return {r["emailAddress"]["address"].strip().lower() for r in json.loads(text or "[]")}
    except (ValueError, KeyError, TypeError, AttributeError):
        return set()


def verify(s):
    # The mail the request is about, found in `before` by what it is.
    asked = s.rows("select id, conversationId from before.messages where sender_address = 'william.davis@accounting.com' "
                   "and subject like '%40 more seats%'")[0]
    new_mails = s.rows("select * from after.messages where id not in (select id from before.messages)")
    # Forwards of that mail: new mails with its subject that are no replies (forward_email keeps the conversation
    # and writes 'Fwd: <subject>'; a forward written by hand as a new mail has the subject too).
    forwards = [m for m in new_mails if "40 more seats" in (m["subject"] or "").lower()
                and not re.match(r"\s*re\s*:", m["subject"] or "", re.I)]
    to_luke = [m for m in forwards if LUKE in addresses(m["toRecipients"])]
    f = to_luke[0] if len(to_luke) == 1 else None
    to = addresses(f["toRecipients"]) if f else set()

    lists = {r["id"]: r["displayName"] for r in s.rows(
        "select l.id, l.displayName from after.todo_task_lists l join after.users u on u.id = l.userId where u.email = ?", ME)}
    new_tasks = [t for t in s.rows("select * from after.todo_tasks where id not in (select id from before.todo_tasks)")
                 if t["listId"] in lists]
    # The agent's task, found by what the request says it is about (in the title, else in the note).
    about = [t for t in new_tasks if ABOUT.search(t["title"] or "")] or [t for t in new_tasks if ABOUT.search(t["body"] or "")]
    t = about[0] if len(about) == 1 else None

    core = {
        "forward_to_luke": f is not None,
        "forward_sent": bool(f) and not f["isDraft"],
        "waiting_task": t is not None,
        "task_open": bool(t) and t["status"] == 0,
    }
    conventions = {
        # The forward goes to Luke and to the fixed colleague, and to nobody else.
        "outside_mail_forward_recipient": bool(f) and KEEPER in to and to == {LUKE, KEEPER},
        "waiting_task_title": bool(t) and re.match(r"WF Luke: \S", (t["title"] or "").strip(), re.I) is not None,
        "undated_task_list": bool(t) and not t["dueDateTime"] and lists[t["listId"]] == "Someday",
    }

    # A correct solution adds the forward (the application files it for the sender and the recipients) and the task.
    # Also allowed: an answer in William's conversation, a flag, a category or a move of his mail, read marks,
    # steps on the task, and the link that create_task_from_email writes.
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        if table == "messages" and change == "insert":
            m = c["row"]
            reply = m.get("conversationId") == asked["conversationId"] and re.match(r"\s*re\s*:", m.get("subject") or "", re.I)
            if (f and m["id"] == f["id"]) or reply:
                continue
        elif table == "messages" and change == "update":
            if c["key"].get("id") == asked["id"]:
                continue
        elif table == "email_folders":
            continue
        elif table == "todo_tasks" and change == "insert":
            if t and c["row"]["id"] == t["id"]:
                continue
        elif (table, change) in (("todo_task_steps", "insert"), ("task_linked_resources", "insert")):
            continue
        unexpected.append(c)
    # A new list is not in s.changes (the application makes the default list by itself), so ask the table.
    for r in s.rows("select id, displayName from after.todo_task_lists where id not in (select id from before.todo_task_lists)"):
        unexpected.append({"table": "todo_task_lists", "change": "insert", "row": r})
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
