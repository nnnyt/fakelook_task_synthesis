"""Recipes of the contacts area: contacts, written the way the application stores them."""
import json

_LISTS = ("emailAddresses", "businessPhones", "homePhones", "categories")
_ADDRESSES = ("businessAddress", "homeAddress", "otherAddress")


def _user(w, email):
    rows = w.q("select id from users where lower(email) = lower(?)", email)
    if not rows:
        some = [r["email"] for r in w.q("select email from users order by id limit 5")]
        raise ValueError(f"no user with the mail address {email!r}; users are e.g. {some}")
    return rows[0]["id"]


def add_contact(w, name, email=None, owner=None, created=None, modified=None, **columns):
    """A contact card: one row in contacts, as create_contact writes it.

    name: the display name ('Rahul Lewis'). email: one mail address, or a list of addresses;
    stored as emailAddresses [{"name": name, "address": ...}].
    owner: None for a company contact (createdBy NULL, like all 246 contacts of the base
    database: every account sees it), or the mail address of an existing user for a private
    contact of that user (createdBy = that user; create_contact always writes the logged-in
    user here).
    created, modified: UTC, '2025-09-30 14:05'; created defaults to the application's date,
    modified to created.
    columns: any other column of contacts: givenName, surname, middleName, companyName,
    jobTitle, department, officeLocation, mobilePhone, personalNotes, birthday as text;
    businessPhones, homePhones, categories as lists of text; businessAddress, homeAddress,
    otherAddress as dicts with street, city, state, postalCode, countryOrRegion. Columns that
    are not given stay NULL, as the tool leaves them (the tools then show null or []).

    The tools show the contact to the logged-in user (list_contacts, get_contact,
    search_people) when owner is None or the logged-in user. A private contact of another
    user is not shown. A company contact is also not shown when user_contacts has a row
    (logged-in user, contact, isHidden=1): see hide_contact.
    Returns the contact id.
    """
    if not name or not str(name).strip():
        raise ValueError("a contact needs a display name")
    w._check("contacts", columns)
    for key in ("id", "createdBy", "displayName", "createdDateTime", "lastModifiedDateTime"):
        if key in columns:
            raise ValueError(f"give {key} with the arguments name, owner, created, modified, not as a column")
    row = {"displayName": name, "createdBy": None if owner is None else _user(w, owner)}
    if email is not None or "emailAddresses" in columns:
        given = columns.pop("emailAddresses", None)
        if email is not None:
            given = [email] if isinstance(email, str) else list(email)
        mails = []
        for a in given:
            a = {"name": name, "address": a} if isinstance(a, str) else dict(a)
            if "@" not in str(a.get("address", "")):
                raise ValueError(f"{a.get('address')!r} is not a mail address; the application rejects it too")
            mails.append(a)
        row["emailAddresses"] = json.dumps(mails)
    for key, value in columns.items():
        if key in _LISTS:
            if isinstance(value, str) or not isinstance(value, (list, tuple)):
                raise ValueError(f"{key} must be a list, e.g. ['+1-555-0100']")
            value = json.dumps(list(value))
        elif key in _ADDRESSES:
            if not isinstance(value, dict):
                raise ValueError(f"{key} must be a dict with street, city, state, postalCode, countryOrRegion")
            bad = set(value) - {"street", "city", "state", "postalCode", "countryOrRegion"}
            if bad:
                raise ValueError(f"{key} has no part {sorted(bad)}; its parts are street, city, state, postalCode, countryOrRegion")
            value = json.dumps(value)
        elif value is not None and not isinstance(value, str):
            raise ValueError(f"{key} must be text")
        row[key] = value
    row["createdDateTime"] = w.iso(created) if created else w.today
    row["lastModifiedDateTime"] = w.iso(modified) if modified else row["createdDateTime"]
    return w.insert("contacts", **row)


def hide_contact(w, name, user=None):
    """What delete_contact stores when a user deletes a company contact: the contact row stays,
    and one row (user, contact, isFavorite=0, isHidden=1) goes into user_contacts.

    name: the display name or a mail address of an existing company contact (createdBy NULL).
    user: the mail address of the user who deleted it; defaults to the logged-in user.
    After this, list_contacts and get_contact do not show the contact to that user, and
    update_contact and delete_contact answer ItemNotFound; search_people still shows the
    person when a user with the same mail address exists. Returns the contact id.
    """
    uid = w.me["id"] if user is None else _user(w, user)
    rows = w.q("select id from contacts where createdBy is null and (displayName = ? or emailAddresses like ?)",
               name, f'%"{name}"%')
    if len(rows) != 1:
        raise ValueError(f"{len(rows)} company contacts match {name!r}, need exactly 1; give the display name or the mail address")
    cid = rows[0]["id"]
    if w.q("select 1 from user_contacts where userId = ? and contactId = ?", uid, cid):
        w.update("user_contacts", "userId = ? and contactId = ?", (uid, cid), isHidden=1)
    else:
        w.insert("user_contacts", userId=uid, contactId=cid, isFavorite=0, isHidden=1)
    return cid
