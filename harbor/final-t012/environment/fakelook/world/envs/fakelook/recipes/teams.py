"""Recipes of the teams area: channels, channel messages and chat messages, written the way
the application stores them."""


def _user(w, email):
    rows = w.q("select id, displayName, email from users where lower(email) = lower(?)", email)
    if not rows:
        some = [r["email"] for r in w.q("select email from users order by id limit 5")]
        raise ValueError(f"no user with the mail address {email!r}; users are e.g. {some}")
    return rows[0]


def _team(w, team):
    rows = w.q("select id, displayName from teams where lower(displayName) = lower(?)", team)
    if not rows:
        raise ValueError(f"no team named {team!r}; teams are {[r['displayName'] for r in w.q('select displayName from teams order by id')]}")
    return rows[0]


def _channel(w, team, channel):
    rows = w.q("select id from channels where teamId = ? and lower(displayName) = lower(?)", team["id"], channel)
    if not rows:
        names = [r["displayName"] for r in w.q("select displayName from channels where teamId = ? order by id", team["id"])]
        raise ValueError(f"the team {team['displayName']} has no channel named {channel!r}; its channels are {names}")
    return rows[0]["id"]


def _member(w, team, user):
    if not w.q("select 1 from team_members where teamId = ? and userId = ?", team["id"], user["id"]):
        some = [r["email"] for r in w.q("select email from team_members where teamId = ? order by id limit 12", team["id"])]
        raise ValueError(f"{user['email']} is not a member of the team {team['displayName']}; members are e.g. {some}")


def add_channel(w, team, name, description=None, creator=None, created=None, **columns):
    """A channel in a team, as create_channel writes it: one row in channels and one row in
    drive_items (the channel's files folder, in the root folder of the team's drive).

    team: the name of a team ('Product'). name: the channel's name, at most 50 characters,
    not yet used in the team. description: text; the tool stores '<name> channel' when none
    is given, and so does this recipe. creator: the mail address of a member of the team,
    stored only as the creator of the files folder (a channel has no creator column);
    defaults to the logged-in user. created: UTC, '2025-09-30 14:05'; defaults to the
    application's date.
    columns: any other column of channels: membershipType ('standard', 'private',
    'shared'), isFavoriteByDefault, moderationMode, layout.

    list_team_channels and get_channel show the channel when the logged-in user is a member
    of the team (Deborah Hamilton: 'Product' and 'All Company'); every other team answers
    'Access denied'. Returns the channel id.
    """
    t = _team(w, team)
    if not name or len(name) > 50:
        raise ValueError("a channel needs a name of 1 to 50 characters")
    if w.q("select 1 from channels where teamId = ? and lower(displayName) = lower(?)", t["id"], name):
        raise ValueError(f"the team {t['displayName']} already has a channel named {name!r}; the application rejects a second one")
    w._check("channels", columns)
    for key in ("id", "teamId", "displayName", "description", "createdDateTime", "filesFolderId", "webUrl"):
        if key in columns:
            raise ValueError(f"{key} is set by the recipe (arguments team, name, description, created), not as a column")
    kind = columns.get("membershipType", "standard")
    if kind not in ("standard", "private", "shared"):
        raise ValueError(f"membershipType is 'standard', 'private' or 'shared', not {kind!r}")
    who = _user(w, creator) if creator else {"id": w.me["id"], "displayName": w.me["name"], "email": w.me["email"]}
    _member(w, t, who)
    when = w.iso(created or w.today)
    drive = w.q("select id from drives where teamId = ? order by id limit 1", t["id"])
    folder = None
    if drive:
        root = w.q("select id from drive_items where driveId = ? and parentId is null order by id limit 1", drive[0]["id"])
        if root and not w.q("select 1 from drive_items where driveId = ? and parentId = ? and name = ?", drive[0]["id"], root[0]["id"], name):
            folder = w.insert("drive_items", name=name, driveId=drive[0]["id"], parentId=root[0]["id"], itemType="folder", size=0,
                              createdDateTime=when, lastModifiedDateTime=when,
                              createdByUserId=str(who["id"]), createdByDisplayName=who["displayName"])
    row = dict(teamId=t["id"], displayName=name, description=description if description else f"{name} channel",
               isFavoriteByDefault=0, membershipType="standard", moderationMode="anyone", layout="posts",
               createdDateTime=when, filesFolderId=folder)
    row.update(columns)
    cid = w.insert("channels", **row)
    w.db.execute("update channels set webUrl = ? where id = ?", (f"https://teams.microsoft.com/l/channel/{t['id']}/{cid}", cid))
    return cid


def add_channel_message(w, team, channel, text, sender, time, subject=None, reply_to=None, mentions=(), **columns):
    """A message in a channel, as send_channel_message writes it: one row in channel_messages;
    for a reply also the row in followed_threads that makes the sender follow the thread;
    for each mention one row in message_mentions.

    team, channel: the names of a team and of one of its channels ('All Company',
    'Announcements'). text: the body. sender: the mail address of a member of the team
    ('system@cultivacore.com' is the System Bot, a member of every team). time: UTC,
    '2025-09-30 14:05'. subject: a subject line; None, as in 99% of the existing messages.
    reply_to: the id of an earlier message of the same channel (the value an earlier call of
    this recipe returned); the application also allows a reply to a reply.
    mentions: mail addresses of users; each is stored as a mention '@<display name>' and
    get_channel_message lists it under mentions (send_channel_message itself never writes
    mentions; write '@<display name>' in the text too, as the existing messages do).
    columns: any other column of channel_messages: importance ('normal', 'high'),
    bodyContentType ('text', 'html'), lastModifiedDateTime (an edited message),
    deletedDateTime (a deleted message: no tool shows it), messageType.

    The tools show the message when the logged-in user is a member of the team (Deborah
    Hamilton: 'Product' and 'All Company'), the message is not deleted, and:
    get_channel_message shows it by its id at any time; get_channel_messages shows only the
    50 newest messages of the channel (replies count) whose time is not after the
    application's clock (which starts at 2025-10-14 00:00 UTC), with the first 100 characters
    of the text. In a busy channel 50 messages are four days; put a history that must be
    found into a quiet channel or a new one (add_channel). Returns the message id.
    """
    t = _team(w, team)
    cid = _channel(w, t, channel)
    who = _user(w, sender)
    _member(w, t, who)
    if not text:
        raise ValueError("a message needs a text")
    w._check("channel_messages", columns)
    for key in ("id", "channelId", "teamId", "createdDateTime", "subject", "bodyContent", "fromUserId", "fromDisplayName", "fromEmail", "replyToId", "etag", "webUrl"):
        if key in columns:
            raise ValueError(f"{key} is set by the recipe (arguments team, channel, text, sender, time, subject, reply_to), not as a column")
    when = w.iso(time)
    if reply_to is not None:
        parent = w.q("select channelId, deletedDateTime, createdDateTime from channel_messages where id = ?", reply_to)
        if not parent or parent[0]["channelId"] != cid or parent[0]["deletedDateTime"]:
            raise ValueError(f"reply_to={reply_to!r} is not a message of the channel {channel!r} that still exists; the application rejects such a reply")
        if parent[0]["createdDateTime"] > when:
            raise ValueError(f"the reply at {when} is earlier than the message it answers ({parent[0]['createdDateTime']})")
    row = dict(channelId=cid, teamId=t["id"], createdDateTime=when, subject=subject, bodyContentType="text", bodyContent=text,
               fromUserId=who["id"], fromDisplayName=who["displayName"], fromEmail=who["email"], replyToId=reply_to,
               messageType="message", importance="normal", isPinned=0)
    row.update(columns)
    mid = w.insert("channel_messages", **row)
    w.db.execute("update channel_messages set etag = ?, webUrl = ? where id = ?",
                 (str(mid), f"https://teams.microsoft.com/l/message/{t['id']}/{cid}/{mid}", mid))
    if reply_to is not None and not w.q("select 1 from followed_threads where userId = ? and messageId = ? and channelId = ?", who["id"], reply_to, cid):
        w.insert("followed_threads", userId=who["id"], messageId=reply_to, channelId=cid, followedDateTime=when, lastReadDateTime=when, unreadCount=0)
    for address in mentions:
        m = _user(w, address)
        w.insert("message_mentions", messageId=mid, mentionText="@" + m["displayName"], mentionedUserId=m["id"],
                 mentionedUserDisplayName=m["displayName"], mentionedUserPrincipalName=m["email"])
    return mid


def add_chat_message(w, text, sender, time, to=None, topic=None, **columns):
    """A message in a chat: one row in chat_messages. No tool of the account writes into a
    chat; the row is a copy of how the existing chat messages are stored.

    text: the body. sender: the mail address of the author. time: UTC, '2025-09-30 14:05'.
    Give exactly one of to and topic:
    to: the mail address of the other person of a direct chat (a one-on-one chat). When
    sender and to have no direct chat yet, the recipe makes one (a row in chats and two rows
    in chat_members).
    topic: the topic of an existing group chat ('Design & Discovery'); the sender must be a
    member of it.
    columns: any other column of chat_messages: subject, importance, bodyContentType,
    replyToId, deletedDateTime.

    The tools show the message when the logged-in user is a member of the chat and its time
    is not after the application's clock (which starts at 2025-10-14 00:00 UTC):
    search_chat_messages finds it by a word of the text (whole text returned),
    get_chat_messages lists the chat newest first with pages of at most 50, list_user_chats
    shows only the newest message of each chat. A chat without the logged-in user is closed.
    Returns the message id.
    """
    if (to is None) == (topic is None):
        raise ValueError("give exactly one of to (direct chat) and topic (group chat)")
    who = _user(w, sender)
    if not text:
        raise ValueError("a message needs a text")
    w._check("chat_messages", columns)
    for key in ("id", "chatId", "createdDateTime", "bodyContent", "fromUserId", "fromDisplayName", "fromEmail"):
        if key in columns:
            raise ValueError(f"{key} is set by the recipe (arguments text, sender, time, to, topic), not as a column")
    when = w.iso(time)
    if topic is not None:
        chats = w.q("select id from chats where chatType = 'group' and lower(topic) = lower(?)", topic)
        if len(chats) != 1:
            mine = [r["topic"] for r in w.q("select c.topic from chats c join chat_members m on m.chatId = c.id where c.chatType = 'group' and m.userId = ? order by c.id", w.me["id"])]
            raise ValueError(f"{len(chats)} group chats have the topic {topic!r}; the group chats of the logged-in user are {mine}")
        chat = chats[0]["id"]
        if not w.q("select 1 from chat_members where chatId = ? and userId = ?", chat, who["id"]):
            members = [r["email"] for r in w.q("select email from chat_members where chatId = ? order by id", chat)]
            raise ValueError(f"{who['email']} is not a member of the chat {topic!r}; members are {members}")
    else:
        other = _user(w, to)
        if other["id"] == who["id"]:
            raise ValueError("sender and to are the same person")
        chats = w.q("select c.id from chats c where c.chatType = 'oneOnOne' "
                    "and (select count(*) from chat_members m where m.chatId = c.id) = 2 "
                    "and exists (select 1 from chat_members m where m.chatId = c.id and m.userId = ?) "
                    "and exists (select 1 from chat_members m where m.chatId = c.id and m.userId = ?) order by c.id limit 1",
                    who["id"], other["id"])
        if chats:
            chat = chats[0]["id"]
        else:
            chat = w.insert("chats", topic=None, createdDateTime=when, lastUpdatedDateTime=when, chatType="oneOnOne", unreadCount=0, provisioningState="ready")
            w.db.execute("update chats set webUrl = ? where id = ?", (f"/teams/v2/chat/dm/{chat}/", chat))
            for u in (who, other):
                w.insert("chat_members", chatId=chat, userId=u["id"], displayName=u["displayName"], email=u["email"], roles="member")
    row = dict(chatId=chat, createdDateTime=when, bodyContentType="text", bodyContent=text, fromUserId=who["id"],
               fromDisplayName=who["displayName"], fromEmail=who["email"], messageType="message", importance="normal", isPinned=0)
    row.update(columns)
    return w.insert("chat_messages", **row)
