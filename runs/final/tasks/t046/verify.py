"""One new card for Rebecca Adeyemi with the company, title, mail address, phone and Nashville address of Mary's mail and the department that the cards of outside directors carry, and one new open to-do task of Deborah about the overview, due on 22 October, with the reminder that her dated tasks carry."""
import json
import re
from datetime import date, timedelta

ME = "deborah.hamilton@cultivacore.com"
EMAIL = "rebecca.adeyemi@healthcaresolutions.com"
DUE = "2025-10-22"
ABOUT = re.compile(r"schedul|\bapi\b|overview|roadmap|adeyemi|rebecca|healthcare|integration", re.I)


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def _day(text):
    try:
        return date.fromisoformat((text or "")[:10])
    except ValueError:
        return None


def _addresses(text):
    out = set()
    for r in _json(text, []):
        try:
            out.add(r["emailAddress"]["address"].strip().lower())
        except (KeyError, TypeError, AttributeError):
            pass
    return out


def verify(s):
    # ---- the card: found by the person the request names, not by a convention
    new_cards = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    mine = [c for c in new_cards if "adeyemi" in (c["displayName"] or "").lower() or EMAIL in (c["emailAddresses"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None
    address = _json(c["businessAddress"], {}) if c else {}
    whole = " ".join(str(v) for v in address.values()).lower()
    phones = (_json(c["businessPhones"], []) + [c["mobilePhone"] or ""]) if c else []
    digits = [re.sub(r"\D", "", str(p)) for p in phones]
    name = (c["displayName"] or "").lower() if c else ""
    title = (c["jobTitle"] or "").lower() if c else ""

    # ---- the task: a new task on one of her lists, found by what the request says it is about
    lists = {r["id"] for r in s.rows(
        "select l.id from after.todo_task_lists l join after.users u on u.id = l.userId where u.email = ?", ME)}
    new_tasks = [t for t in s.rows("select * from after.todo_tasks where id not in (select id from before.todo_tasks)")
                 if t["listId"] in lists]
    about = [t for t in new_tasks if ABOUT.search(t["title"] or "") or ABOUT.search(t["body"] or "")]
    t = about[0] if len(about) == 1 else None
    due = (t["dueDateTime"] or "") if t else ""
    reminder = (t["reminderDateTime"] or "") if t else ""

    core = {
        "one_card": c is not None and len(new_cards) == 1,
        "name": "rebecca" in name and "adeyemi" in name,
        "email": bool(c) and any(str(e.get("address", "")).strip().lower() == EMAIL
                                 for e in _json(c["emailAddresses"], []) if isinstance(e, dict)),
        "company": bool(c) and "healthcare solutions" in (c["companyName"] or "").lower(),
        "job_title": "director" in title and "digital health" in title,
        "phone": any(d.endswith("6155550147") for d in digits),
        "address": "nashville" in whole and "charlotte" in whole,
        "one_task": t is not None and len(new_tasks) == 1,
        "task_open": bool(t) and t["status"] == 0,
        "task_due": due[:10] == DUE,
    }
    conventions = {
        # reminderDateTime is not null and date(reminderDateTime) = date(dueDateTime, '-2 days') at 09:00
        "task_reminder_before_due": bool(t) and _day(due) is not None and _day(reminder) == _day(due) - timedelta(days=2)
                                    and reminder[11:16] == "09:00",
        # department = 'External - Executive'
        "external_executive_department": bool(c) and (c["department"] or "").strip() == "External - Executive",
    }

    # A correct solution adds the card and the task. Also allowed: a mail to colleagues (an answer to
    # Mary), a flag, read mark, category or move of her mail, steps on the task, and what
    # create_task_from_email writes (the link, the flag).
    request = s.value("select id from before.messages where subject = 'Healthcare Solutions: Rebecca Adeyemi and the scheduling API'")

    def allowed(ch):
        table, change = ch["table"], ch["change"]
        if table == "contacts":
            return change == "insert" and c is not None and ch["row"]["id"] == c["id"]
        if table == "todo_tasks":
            return change == "insert" and t is not None and ch["row"]["id"] == t["id"]
        if (table, change) in (("todo_task_steps", "insert"), ("task_linked_resources", "insert")):
            return True
        if table == "messages":
            if change == "insert":
                m = ch["row"]
                to = _addresses(m.get("toRecipients")) | _addresses(m.get("ccRecipients")) | _addresses(m.get("bccRecipients"))
                return bool(to) and all(a.endswith("@cultivacore.com") for a in to)
            if change == "update":
                return ch.get("key", {}).get("id") == request
            return False
        if table in ("email_folders", "folders"):
            return change in ("insert", "update")
        return False

    unexpected = [ch for ch in s.changes if not allowed(ch)]
    # A new list is not in s.changes (the application makes the default list by itself), so ask the table.
    for r in s.rows("select id, displayName from after.todo_task_lists where id not in (select id from before.todo_task_lists)"):
        unexpected.append({"table": "todo_task_lists", "change": "insert", "row": r})
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
