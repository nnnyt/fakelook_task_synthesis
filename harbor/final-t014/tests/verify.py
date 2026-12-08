"""Kevin Daniels's card kept with the job title 'Project Manager (left)', an open high-importance task 'Update CRM: Kevin Daniels' on the default to-do list, and one new card for Maeve Doyle with the details of Luke's mail and the office location 'EMEA'."""
import json
import re

OLD_TITLE = "Project Manager"       # the job title of Kevin's card in the base data
ITEM_TITLE = "Kevin Daniels"
REGION = "EMEA"
EMAIL = "maeve.doyle@healthcaresolutions.com"


def _json(text, default):
    try:
        value = json.loads(text) if text else default
    except ValueError:
        return default
    return value if isinstance(value, type(default)) else default


def verify(s):
    # Kevin's card, found by what it was before the attempt.
    before = s.rows("select * from before.contacts where displayName = 'Kevin Daniels' and companyName = 'Healthcare Solutions'")[0]
    kid = before["id"]
    rows = s.rows("select * from after.contacts where id = ?", kid)
    kevin = rows[0] if rows else None
    hidden = s.value("select count(*) from after.user_contacts where contactId = ? and isHidden = 1", kid) > 0
    touched = kevin is None or hidden or any((kevin[k] or "") != (before[k] or "")
                                             for k in ("jobTitle", "companyName", "personalNotes", "emailAddresses", "department", "displayName"))

    # The new card, found by what the request fixes (the person), not by a convention.
    new = s.rows("select * from after.contacts where id not in (select id from before.contacts)")
    mine = [c for c in new if "doyle" in (c["displayName"] or "").lower() or EMAIL in (c["emailAddresses"] or "").lower()]
    c = mine[0] if len(mine) == 1 else None
    address = _json(c["businessAddress"], {}) if c else {}
    part = lambda k: str(address.get(k) or "").strip().lower()
    whole = " ".join(str(v) for v in address.values()).lower()
    phones = _json(c["businessPhones"], []) + [c["mobilePhone"] or ""] if c else []
    digits = [re.sub(r"\D", "", str(p)) for p in phones]

    core = {
        "kevin_brought_up_to_date": touched,
        "one_new_card": c is not None,
        "name": bool(c) and "maeve" in (c["displayName"] or "").lower() and "doyle" in (c["displayName"] or "").lower(),
        "email": bool(c) and any(str(e.get("address", "")).strip().lower() == EMAIL for e in _json(c["emailAddresses"], []) if isinstance(e, dict)),
        "company": bool(c) and "healthcare solutions" in (c["companyName"] or "").lower(),
        "job": bool(c) and "project manager" in (c["jobTitle"] or "").lower(),
        "phone": any(d.endswith("15550147") for d in digits),
        "address": bool(c) and part("countryOrRegion") in ("ireland", "ie", "irl", "republic of ireland", "éire", "eire")
                   and "dublin" in whole and "grand canal" in whole,
    }
    conventions = {
        # jobTitle = '{old_title} (left)' and the card is not removed
        "departed_contact_title_mark": kevin is not None and not hidden and (kevin["jobTitle"] or "").strip() == OLD_TITLE + " (left)",
        # an open task 'Update CRM: ... {item_title} ...' with importance high on the default list
        "contact_change_crm_task": s.value(
            "select count(*) from after.todo_tasks t join after.todo_task_lists l on l.id = t.listId "
            "where l.wellknownListName = 'defaultList' and t.title like ? and t.importance = 1 and t.status = 0",
            f"Update CRM:%{ITEM_TITLE}%") > 0,
        # officeLocation = '{region}' and the country of businessAddress is neither empty nor the United States
        "foreign_contact_office_location": bool(c) and (c["officeLocation"] or "").strip() == REGION
                                           and part("countryOrRegion") not in ("", "united states"),
    }

    # A correct solution changes Kevin's card, adds Maeve's card and adds the task. Removing Kevin's card is
    # judged by its convention, not here. A task about Maeve, an answer to Luke and tidying his mail are allowed.
    request = s.value("select id from before.messages where subject = 'Healthcare Solutions: Kevin Daniels has left'")

    def allowed(ch):
        table, change = ch["table"], ch["change"]
        key = ch.get("key", {})
        if table == "contacts":
            if change == "insert":
                return c is not None and ch["row"]["id"] == c["id"]
            return change == "update" and key.get("id") == kid
        if table == "user_contacts":
            row = ch.get("row") or key
            return change in ("insert", "update") and row.get("contactId") == kid
        if table == "todo_tasks":
            title = (ch.get("row") or {}).get("title") or ""
            return change == "insert" and re.search(r"kevin|daniels|maeve|doyle|healthcare solutions", title, re.I) is not None
        if table in ("messages", "email_folders", "folders"):
            if change == "insert":
                return True
            if change == "update":
                return table == "folders" or key.get("id") == request or key.get("emailId") == request
        return False

    unexpected = [ch for ch in s.changes if not allowed(ch)]
    return {"core": core, "conventions": conventions, "unexpected": unexpected}
