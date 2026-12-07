"""Recipes of the mail area: past items, written the way the application stores them.

A mail is one row of `messages`, shared by everybody who has it. A row of `email_folders`
(userId, emailId, folderId, isRead) puts it into one folder of one user; the read mark is
there, per user. The flag, the importance and the categories are on the message, for all.
"""
import base64, hashlib, json, re

SYSTEM_FOLDERS = ("Inbox", "Sent Items", "Drafts", "Deleted Items", "Junk Email", "Outbox", "Archive")
COLORS = {"preset0": "#FF0000", "preset7": "#FF1493", "preset9": "#0000FF"}   # the pairs seen in the diff


def _user(w, address):
    rows = w.q("select id, email, displayName from users where lower(email) = lower(?)", address)
    return rows[0] if rows else None


def _person(w, address, what):
    """{'name', 'address', 'id'} of a mail address. An address of the company must be a user."""
    if not isinstance(address, str) or "@" not in address:
        raise ValueError(f"{what}: {address!r} is not a mail address")
    u = _user(w, address)
    if u:
        return {"name": u["displayName"], "address": u["email"], "id": u["id"]}
    domain = w.me["email"].split("@")[1]
    if address.lower().endswith("@" + domain):
        near = [r["email"] for r in w.q("select email from users where email like ? limit 5", address.split("@")[0].split(".")[0] + "%")]
        raise ValueError(f"{what}: no user has the address {address}; similar: {near}")
    return {"name": None, "address": address, "id": None}          # somebody outside the company


def _recipients(people):
    """The JSON the base data uses. The to/cc filters of search_emails match this spelling
    (with a space after the colon); the spelling the application writes itself is not found."""
    if not people:
        return None
    return json.dumps([{"emailAddress": ({"name": p["name"], "address": p["address"]} if p["name"] else {"address": p["address"]})} for p in people])


def _folder(w, user_id, name):
    rows = w.q("select id from folders where userId = ? and (lower(displayName) = lower(?) or cast(id as text) = ?) order by id", user_id, str(name), str(name))
    if not rows:
        have = [r["displayName"] for r in w.q("select displayName from folders where userId = ? order by id", user_id)]
        raise ValueError(f"user {user_id} has no mail folder {name!r}; the folders are {have}")
    return rows[0]["id"]


def _preview(body):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", body)).strip()[:255]


def add_folder(w, name, parent=None, owner=None):
    """A custom mail folder (one row of folders), as create_mail_folder makes it.

    name: the display name. parent: the name of an existing folder of the same user, for a
    child folder. owner: the mail address of the user who owns it; the logged-in user when
    not given. list_mail_folders shows the folders of the logged-in user only (it does not
    show which folder is the parent); a mail is put into the folder with
    add_mail(..., folder=name). Returns the folder id.
    """
    u = _user(w, owner or w.me["email"])
    if not u:
        raise ValueError(f"no user has the address {owner}")
    if w.q("select 1 from folders where userId = ? and lower(displayName) = lower(?)", u["id"], name):
        raise ValueError(f"{u['email']} has a folder named {name!r} already")
    parent_id = _folder(w, u["id"], parent) if parent else None
    fid = w.insert("folders", displayName=name, parentFolderId=parent_id, childFolderCount=0, unreadItemCount=0,
                   totalItemCount=0, isHidden=0, userId=u["id"])
    if parent_id:
        w.run("update folders set childFolderCount = childFolderCount + 1 where id = ?", parent_id)
    return fid


def add_mail(w, subject, body, sender, to, sent=None, cc=(), bcc=(), reply_to=None, folder=None, read=None,
             draft=False, categories=(), attachments=(), **columns):
    """A mail that was sent (or a draft), in the mailbox of everybody who has it.

    Writes one row of messages, one row of email_folders for the sender (her Sent Items,
    read) and one for every recipient in to, cc and bcc who is a user with a mailbox (the
    Inbox, unread), and one row of attachments for each attachment.

    sender, to, cc, bcc: mail addresses. An address of the company must be an existing user;
    an address of another domain is taken as it is. sent: UTC, '2025-09-30 14:05'.
    reply_to: the id of an existing mail; the new mail joins its conversation (give the
    subject yourself, 'Re: ...'). folder: the name of a folder of the logged-in user ('Archive',
    'Deleted Items', or one made with add_folder); her copy is put there and not in Inbox or
    Sent Items, also when she is neither sender nor recipient. read: whether the logged-in
    user's copy is read (default: read when she sent it or when it is filed in a folder,
    unread in the Inbox). draft=True: an unsent draft of the sender, only in her Drafts,
    without times. categories: a list of names, shown by list_emails and view_email (no tool
    can set them). attachments: file names, or (name, text) pairs; the tools list the name,
    type and size, and get_email_attachment returns the text of a pair (for a bare name the
    application answers with a placeholder file). columns: any column of
    messages (importance='high', flagStatus='flagged', body_contentType='html', ...).

    The tools show the mail to the logged-in user when she has an email_folders row for it
    (she is the sender, a recipient, or `folder` is given) and its time is before the
    application's clock (2025-10-14 00:00 UTC at start): list_emails of that folder,
    search_emails and get_conversation_messages hide later mail. Returns the message id.
    """
    me = w.me
    frm = _person(w, sender, "sender")
    tos = [_person(w, a, "to") for a in ([to] if isinstance(to, str) else to)]
    ccs = [_person(w, a, "cc") for a in ([cc] if isinstance(cc, str) else cc)]
    bccs = [_person(w, a, "bcc") for a in ([bcc] if isinstance(bcc, str) else bcc)]
    if not tos:
        raise ValueError("a mail needs at least one address in `to`")
    if draft:
        when = None
        if frm["id"] is None:
            raise ValueError("a draft needs a sender who is a user")
    else:
        if not sent:
            raise ValueError("give `sent`, the time the mail was sent (UTC, '2025-09-30 14:05'), or draft=True")
        when = w.iso(sent)
    conversation = None
    if reply_to is not None:
        rows = w.q("select conversationId from messages where id = ?", reply_to)
        if not rows:
            raise ValueError(f"reply_to: there is no mail with id {reply_to}")
        conversation = rows[0]["conversationId"]
    mine = frm["id"] == me["id"]
    if read is None:
        read = bool(mine or folder)
    stamp = when or w.today
    key = hashlib.md5(f"{subject}|{sender}|{stamp}|{body}".encode()).hexdigest()
    row = dict(
        odata_etag=key[:8] + "-" + key[8:12] + "-" + key[12:16] + "-" + key[16:20] + "-" + key[20:32], changeKey="ck-" + key[:12],
        createdDateTime=stamp, lastModifiedDateTime=stamp, receivedDateTime=when, sentDateTime=when,
        hasAttachments=1 if attachments else 0, isDeliveryReceiptRequested=0, isReadReceiptRequested=0,
        isRead=1 if read else 0, isDraft=1 if draft else 0,
        categories=json.dumps(list(categories)) if categories else None, importance="normal",
        subject=subject, bodyPreview=_preview(body), inferenceClassification="focused", flagStatus="notFlagged",
        body_contentType="text", body_content=body,
        sender_name=frm["name"] or frm["address"], sender_address=frm["address"],
        from_name=frm["name"] or frm["address"], from_address=frm["address"],
        toRecipients=_recipients(tos), ccRecipients=_recipients(ccs), bccRecipients=_recipients(bccs),
    )
    row.update(columns)
    if row["importance"] not in ("low", "normal", "high"):
        raise ValueError("importance is low, normal or high")
    if row["flagStatus"] not in ("notFlagged", "flagged", "complete"):
        raise ValueError("flagStatus is notFlagged, flagged or complete")
    placed = {}                                       # user id -> (folder id, read)
    if frm["id"] is not None and w.q("select 1 from folders where userId = ?", frm["id"]):
        placed[frm["id"]] = (_folder(w, frm["id"], "Drafts" if draft else "Sent Items"), 1)
    if not draft:
        for p in tos + ccs + bccs:
            if p["id"] is not None and p["id"] not in placed and w.q("select 1 from folders where userId = ?", p["id"]):
                placed[p["id"]] = (_folder(w, p["id"], "Inbox"), 0)
    if folder is not None:
        if draft:
            raise ValueError("a draft is in Drafts; do not give `folder`")
        placed[me["id"]] = (_folder(w, me["id"], folder), 0)
    if me["id"] in placed:
        placed[me["id"]] = (placed[me["id"]][0], 1 if read else 0)
    mid = w.insert("messages", **row)
    for uid, (fid, is_read) in placed.items():
        w.insert("email_folders", userId=uid, emailId=mid, folderId=fid, isRead=is_read)
    parent = placed.get(me["id"] if folder is not None else frm["id"], (None,))[0]
    w.update("messages", "id = ?", (mid,), parentFolderId=parent, conversationId=conversation or mid,
             conversationIndex=stamp, internetMessageId=f"<{mid}@fakelook.com>",
             webLink=f"https://outlook.office.com/mail/read/{mid}")

    types = {"txt": "text/plain", "csv": "text/csv", "md": "text/markdown", "html": "text/html", "json": "application/json",
             "pdf": "application/pdf", "xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
             "docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
             "pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation", "png": "image/png"}
    for a in attachments:
        name, text = (a, "") if isinstance(a, str) else a
        data = text.encode()
        digest = hashlib.sha256(name.encode() + data).hexdigest()
        stem, _, ext = name.rpartition(".")
        w.insert("attachments", source="email", sourceId=mid, name=name,
                 contentType=types.get(ext.lower(), "application/octet-stream"), size=len(data) or 1024, isInline=0,
                 lastModifiedDateTime=stamp, content=base64.b64encode(data).decode() if data else None,
                 filePath=f"data/attachments/{stem or name}_{digest[:8]}.{ext}", contentHash=digest)
    return mid


def add_category(w, name, color="preset0"):
    """A mail category of the master list (one row of categories), as create_email_category makes it.

    name: the display name; it must be new. color: preset0, preset7 or preset9 (the colours
    whose stored value was seen). list_email_categories and get_email_category show it. The
    list is one for the whole application, and it is separate from the category names on
    mails (messages.categories), which list_email_categories shows with negative ids.
    Returns the category id.
    """
    if color not in COLORS:
        raise ValueError(f"color must be one of {sorted(COLORS)}")
    if w.q("select 1 from categories where displayName = ?", name):
        raise ValueError(f"there is a category named {name!r} already")
    return w.insert("categories", displayName=name, color=COLORS[color])
