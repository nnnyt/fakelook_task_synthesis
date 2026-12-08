"""One new mail from Deborah tells the seven engineers of the reporting export (not Isaac Watson, who is on leave) about the code freeze on 21 October, sent the way her mails to a large group are; and one new task on a to-do list of hers repeats every week for the numbers Donna Ford promised, titled and marked the way such tasks of hers are."""
import json, re

ME_ID = 24
ME = "deborah.hamilton@cultivacore.com"
DONNA = "donna.ford@cultivacore.com"
TEAM = {f"{n}@cultivacore.com" for n in ("karen.robinson", "cameron.wang", "andrew.torres", "susan.adams",
                                          "jessica.fernandez", "nancy.ali", "james.henderson")}
ISAAC = "isaac.watson@cultivacore.com"


def addresses(m, *columns):
    out = set()
    for col in columns:
        out |= {p["emailAddress"]["address"].lower() for p in json.loads(m[col] or "[]")}
    return out


def verify(s):
    # Donna's mail, found by what it is in `before`.
    request = s.value("select id from before.messages where sender_address = ? and subject = 'Reporting export beta: freeze and weekly numbers'", DONNA)

    # The agent's mail, found by what the request fixes: a sent mail of hers that goes to engineers of the export.
    new = s.rows("select * from after.messages where id not in (select id from before.messages)")
    sent = [m for m in new if not m["isDraft"] and (m["sender_address"] or "").lower() == ME]
    to_team = [m for m in sent if addresses(m, "toRecipients", "ccRecipients", "bccRecipients") & (TEAM | {ISAAC})]
    mail = to_team[0] if len(to_team) == 1 else None
    people = addresses(mail, "toRecipients", "ccRecipients", "bccRecipients") if mail else set()
    text = re.sub(r"<[^>]+>", " ", f"{mail['subject']}\n{mail['body_content']}") if mail else ""

    # The agent's task: the new task on a list of hers. Nothing but the request's own words picks it.
    tasks = s.rows("select t.* from after.todo_tasks t join after.todo_task_lists l on l.id = t.listId "
                   "where l.userId = ? and t.id not in (select id from before.todo_tasks)", ME_ID)
    about = [t for t in tasks if re.search(r"number|crash|usage|figure|stat|metric|report|beta|donna", f"{t['title']} {t['body'] or ''}", re.I)]
    if len(about) > 1:      # a second task that only mentions the beta: the one for the numbers is the one that repeats
        about = [t for t in about if t["recurrence"]]
    task = about[0] if len(about) == 1 else None
    recurrence = (task["recurrence"] or "") if task else ""

    core = {
        "one_mail_to_the_engineers": mail is not None,
        "the_seven_without_isaac": mail is not None and TEAM <= people and people <= TEAM | {DONNA, ME},
        "says_when_the_freeze_is": re.search(r"freeze|frozen", text, re.I) is not None and re.search(r"(?<!\d)21(?!\d)", text) is not None,
        "one_task_for_the_numbers": task is not None,
        "task_repeats_weekly": "FREQ=WEEKLY" in recurrence and "BYDAY=MO,TU" not in recurrence,
        "task_is_open": task is not None and not task["status"],
    }
    conventions = {
        # recurrence is not null and categories like '%"Green category"%'
        "recurring_task_colour": task is not None and bool(recurrence) and '"Green category"' in (task["categories"] or ""),
        # title like '_% (from Donna)'
        "waiting_task_title": task is not None and re.fullmatch(r".+ \(from donna\)", task["title"].strip(), re.I | re.S) is not None,
        # importance = 'low'
        "broad_mail_importance": mail is not None and mail["importance"] == "low",
    }

    # A correct solution sends the one mail (the application files it for the sender and every recipient) and adds
    # the one task, with steps if it likes. It may also answer Donna, and flag, mark or file her mail, in a folder
    # it makes if it likes. Nothing else: no second task, no change to a task that was there.
    new_ids = {m["id"] for m in new}
    fine = {m["id"] for m in sent if m is mail or addresses(m, "toRecipients", "ccRecipients", "bccRecipients") <= {DONNA, ME}}
    unexpected = []
    for c in s.changes:
        table, change = c["table"], c["change"]
        row = c.get("row") or c.get("key") or {}
        if table == "messages" and change == "insert" and row.get("id") in fine:
            continue
        if table == "messages" and change == "update" and (row.get("id") == request or row.get("id") in new_ids):
            continue
        if table == "email_folders" and (row.get("emailId") in new_ids or (row.get("emailId") == request and row.get("userId") == ME_ID)):
            continue
        if table == "folders" and change == "insert" and row.get("userId") == ME_ID:
            continue
        if table == "todo_tasks" and change == "insert" and task is not None and row.get("id") == task["id"]:
            continue
        if table == "todo_task_steps" and task is not None and row.get("taskId") == task["id"]:
            continue
        unexpected.append(c)
    kept = s.rows("select f.displayName from after.email_folders ef join after.folders f on f.id = ef.folderId "
                  "where ef.userId = ? and ef.emailId = ?", ME_ID, request)
    if request is not None and (not kept or any(r["displayName"] == "Deleted Items" for r in kept)):
        unexpected.append("Donna's mail was thrown away")
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
