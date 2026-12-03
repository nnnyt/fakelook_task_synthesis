import json
from datetime import datetime, timedelta

ENG = ["jackson.carter", "amelia.brown", "mark.peterson", "mark.clark", "karen.robinson", "cameron.wang",
       "aria.hamilton", "richard.foster", "amelia.hill", "dorothy.bell", "andrew.torres", "mary.ford",
       "jessica.fernandez", "lily.lopez", "ella.chen", "nancy.ali", "james.henderson", "donna.ford"]
PRD = ["gabriel.lopez", "richard.bennett", "emily.bailey", "lisa.lewis", "oliver.baker", "michelle.garcia",
       "evelyn.bailey", "madison.gomez", "richard.wilson", "lucas.wilson"]
SAL = ["matthew.taylor", "stephanie.wilson", "mason.hamilton", "mary.williams", "luke.thompson",
       "ethan.coleman", "elizabeth.foster", "cameron.bryant"]
D = "@cultivacore.com"
ME = "deborah.hamilton" + D
LEAD = {"Engineering": "jackson.carter" + D, "Sales": "matthew.taylor" + D, "Marketing": "caleb.cooper" + D}
MKT = ["caleb.cooper", "dorothy.bryant", "lisa.white", "penelope.alexander", "aria.cooper", "thomas.mitchell", "joseph.moore"]


def pick(pool, i, n=4):
    return [pool[(i * 3 + k) % len(pool)] + D for k in range(n)]


def loc(name):
    return json.dumps({"displayName": name})


def plus(ts, minutes):
    return (datetime.strptime(ts, "%Y-%m-%d %H:%M") + timedelta(minutes=minutes)).strftime("%Y-%m-%d %H:%M")


def confirm(w, team, title, start, to_note=""):
    """meeting_confirmed_to_lead: a 'Confirmed:' mail to the team's lead a few minutes after the meeting
    was created (the application stamps creation 7 days before the start). The Product lead is Deborah
    herself, so Product meetings carry no confirmation."""
    if team not in LEAD:
        return
    created = plus(start.replace("T", " ")[:16], -7 * 24 * 60 + 4)
    day = start[:10]
    w.add_mail(ME, f"Confirmed: {title}", f"Hi,\nthe meeting {title} on {day} is set up and the invitations are out.\nThanks",
               created, to=[LEAD[team]], folder="Sent Items", read=True)


def meeting(w, team, pool, title, start, minutes, i, place, n=4):
    end = plus(start, minutes)
    w.add_event(title, start, end, attendees=pick(pool, i, n), location=loc(place))
    confirm(w, team, title, start)


def apply(w):
    # ---- Engineering: meeting_start_offset (starts at :05 / :35) and meeting_confirmed_to_lead ----
    # existing Engineering Sync events: shift the :30 starts to :35, give them Engineering attendees, add the confirmation
    rows = w.q("select id, startDateTime from calendar_events where title = 'Engineering Sync' order by startDateTime")
    w.shift_events("title = 'Engineering Sync'", 5)
    for i, r in enumerate(rows):
        w.set_attendees(r["id"], pick(ENG, i, 4 + i % 2))
        confirm(w, "Engineering", "Engineering Sync", plus(r["startDateTime"].replace("T", " ")[:16], 5))

    # added Engineering Sync, Design Review and Planning meetings, one of each about every week
    syncs = [("2025-09-16 13:05", 30, "Room 4"), ("2025-09-24 14:35", 45, "Huddle Room"),
             ("2025-09-30 13:35", 30, "Training Room")]
    for i, (s, m, p) in enumerate(syncs):
        meeting(w, "Engineering", ENG, "Engineering Sync", s, m, 20 + i, p)
    reviews = [("2025-09-18 15:05", 60, "Room 4"), ("2025-09-25 11:35", 45, "Huddle Room"),
               ("2025-10-03 15:05", 60, "Training Room"), ("2025-10-07 11:35", 60, "Room 4")]
    for i, (s, m, p) in enumerate(reviews):
        meeting(w, "Engineering", ENG, "Engineering Design Review", s, m, 30 + i, p, n=3 + i % 3)
    plans = [("2025-09-15 14:35", 60, "Huddle Room"), ("2025-09-22 15:05", 90, "Room 4"), ("2025-09-29 10:35", 60, "Training Room"),
             ("2025-10-06 16:05", 45, "Huddle Room"), ("2025-10-13 10:35", 60, "Room 4")]
    for i, (s, m, p) in enumerate(plans):
        meeting(w, "Engineering", ENG, "Engineering Sprint Planning", s, m, 40 + i, p, n=3 + i % 2)

    # ---- other teams: meeting_start_offset contrast (:00 / :30) and meeting_confirmed_to_lead (company) ----
    # Product: existing Product Roadmap Session events move onto :00 / :30, each gets its confirmation
    old = w.q("select id, startDateTime from calendar_events where title = 'Product Roadmap Session' order by startDateTime")
    w.shift_events("title = 'Product Roadmap Session'", -15)
    for r in old:
        if r["startDateTime"] < "2025-10-14":
            confirm(w, "Product", "Product Roadmap Session", plus(r["startDateTime"].replace("T", " ")[:16], -15))
    prod = [("2025-09-17 11:00", 60, "Huddle Room"), ("2025-09-24 14:30", 45, "Room 4"), ("2025-10-01 11:00", 60, "Training Room"),
            ("2025-10-08 14:30", 60, "Huddle Room"), ("2025-10-06 13:00", 45, "Room 4")]
    for i, (s, m, p) in enumerate(prod):
        meeting(w, "Product", PRD, "Product Roadmap Session", s, m, 50 + i, p, n=3 + i % 3)
    # Sales
    sales = [("2025-09-17 16:00", 45, "Room 4"), ("2025-09-25 14:30", 60, "Huddle Room"), ("2025-10-02 15:00", 45, "Training Room"),
             ("2025-10-06 15:30", 60, "Room 4"), ("2025-10-08 16:30", 45, "Huddle Room")]
    for i, (s, m, p) in enumerate(sales):
        meeting(w, "Sales", SAL, "Sales Pipeline Review", s, m, 60 + i, p, n=3 + i % 2)

    # Marketing: a third team that follows meeting_confirmed_to_lead (on :00 / :30)
    mkt = [("2025-09-16 10:00", 45, "Room 4"), ("2025-09-24 15:30", 60, "Huddle Room"), ("2025-10-01 13:00", 45, "Training Room"),
           ("2025-10-06 14:30", 60, "Room 4"), ("2025-10-09 11:00", 45, "Huddle Room")]
    for i, (s, m, p) in enumerate(mkt):
        meeting(w, "Marketing", MKT, "Marketing Campaign Review", s, m, 90 + i, p, n=3)

    # ---- Engineering: routine_mail_filed (copy of each routine mail in the folder 'Engineering Updates') ----
    # both folders of the rule exist, in the order of the rule's values: Engineering Archive (empty, unused here), then Engineering Updates
    aid = w.q("select max(id)+1 n from folders")[0]["n"]
    w.run("insert into folders (id, displayName, parentFolderId, childFolderCount, unreadItemCount, totalItemCount, isHidden, userId) "
          "values (?, 'Engineering Archive', null, 0, 0, 0, 0, 24)", aid)
    fid = aid + 1
    w.run("insert into folders (id, displayName, parentFolderId, childFolderCount, unreadItemCount, totalItemCount, isHidden, userId) "
          "values (?, 'Engineering Updates', null, 0, 0, 0, 0, 24)", fid)
    mails = [
        ("2025-09-15 09:12", "[ENG] Weekly update", "Hi all,\nThis week: the migration is on track, the design review is Thursday.\nRegards"),
        ("2025-09-19 16:20", "[ENG] Reminder: update your sprint tickets", "Hi all,\nPlease update your sprint tickets before the end of the week.\nThanks"),
        ("2025-09-22 08:47", "[ENG] Weekly update", "Hi all,\nThis week: planning on Monday, the release branch is cut on Friday.\nRegards"),
        ("2025-09-26 14:05", "[ENG] Summary: Design Review of 25 September", "Hi all,\nSummary of the review: the cache layer is approved, the queue change needs one more pass.\nRegards"),
        ("2025-09-29 10:31", "[ENG] Weekly update", "Hi all,\nThis week: sync on Tuesday, the staging freeze starts Thursday.\nRegards"),
        ("2025-10-02 17:15", "[ENG] Reminder: on-call handover", "Hi all,\nThe on-call handover is Friday at noon. Please check the runbook.\nThanks"),
        ("2025-10-03 16:40", "[ENG] Summary: sprint review", "Hi all,\nSummary of the sprint review: 14 of 17 tickets are done, three move to the next sprint.\nRegards"),
        ("2025-10-06 09:03", "[ENG] Weekly update", "Hi all,\nThis week: sprint planning on Monday afternoon, the design review is Tuesday.\nRegards"),
        ("2025-10-09 11:26", "[ENG] Reminder: security training", "Hi all,\nThe security training must be done by the end of next week.\nThanks"),
        ("2025-10-10 15:52", "[ENG] Summary: architecture discussion", "Hi all,\nSummary of the architecture discussion: we keep the monolith for now and split billing next quarter.\nRegards"),
        ("2025-10-13 08:55", "[ENG] Weekly update", "Hi all,\nThis week: planning this morning, the sync is on Thursday.\nRegards"),
    ]
    for i, (t, s, b) in enumerate(mails):
        mid = w.add_mail(ME, s, b, t, to=pick(ENG, 70 + i, 6), folder="Sent Items")
        w.run("insert into email_folders (userId, emailId, folderId, isRead) values (24, ?, ?, 1)", mid, fid)
    w.run("update folders set totalItemCount = ? where id = ?", len(mails), fid)

    # ---- Product: routine mails of another team, sent only, no copy in a folder (contrast) ----
    pm = [
        ("2025-09-16 09:40", "[PRD] Weekly update", "Hi all,\nThis week: the roadmap session is on Wednesday, the beta list is final.\nRegards"),
        ("2025-09-23 10:05", "[PRD] Weekly update", "Hi all,\nThis week: interviews on Tuesday, roadmap session on Wednesday.\nRegards"),
        ("2025-09-30 09:25", "[PRD] Weekly update", "Hi all,\nThis week: the roadmap session is on Wednesday, the launch checklist is open.\nRegards"),
        ("2025-10-03 15:10", "[PRD] Reminder: submit feature briefs", "Hi all,\nPlease submit your feature briefs by Monday.\nThanks"),
        ("2025-10-07 09:48", "[PRD] Weekly update", "Hi all,\nThis week: the roadmap session is on Wednesday, the feedback review on Friday.\nRegards"),
        ("2025-10-10 16:02", "[PRD] Summary: user feedback", "Hi all,\nSummary of the feedback round: search and notifications come up most.\nRegards"),
    ]
    for i, (t, s, b) in enumerate(pm):
        w.add_mail(ME, s, b, t, to=pick(PRD, 80 + i, 5), folder="Sent Items")
