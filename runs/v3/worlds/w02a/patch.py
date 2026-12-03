# World w02a: Product team conventions.
#   channel = planning, signoff = Cheers, importance = low, marker = "Short notice: "
# The twin w02b is this file with only the CONFIG block changed.
from datetime import datetime, timedelta

CONFIG = dict(
    channel="planning",          # meeting_channel_announce: where Product announces its meetings
    signoff="Cheers,",           # routine_mail_signoff
    importance="low",            # routine_mail_importance
    marker="Short notice: ",     # announcement_short_notice
)
OTHER_SIGNOFF = "Thanks,"

DEB = "deborah.hamilton@cultivacore.com"
PROD = ["gabriel.lopez@cultivacore.com", "richard.bennett@cultivacore.com",
        "emily.bailey@cultivacore.com", "lisa.lewis@cultivacore.com",
        "oliver.baker@cultivacore.com", "michelle.garcia@cultivacore.com"]
ENG = ["jackson.carter@cultivacore.com", "amelia.brown@cultivacore.com",
       "mark.peterson@cultivacore.com", "cameron.wang@cultivacore.com",
       "karen.robinson@cultivacore.com", "mark.clark@cultivacore.com"]
SALES = ["matthew.taylor@cultivacore.com", "stephanie.wilson@cultivacore.com",
         "mason.hamilton@cultivacore.com", "mary.williams@cultivacore.com",
         "luke.thompson@cultivacore.com"]
NAME = {"gabriel.lopez": "Gabriel", "richard.bennett": "Richard", "emily.bailey": "Emily",
        "lisa.lewis": "Lisa", "oliver.baker": "Oliver", "michelle.garcia": "Michelle",
        "jackson.carter": "Jackson", "amelia.brown": "Amelia", "mark.peterson": "Mark",
        "cameron.wang": "Cameron", "karen.robinson": "Karen", "mark.clark": "Mark",
        "matthew.taylor": "Matthew", "stephanie.wilson": "Stephanie", "mason.hamilton": "Mason",
        "mary.williams": "Mary", "luke.thompson": "Luke", "deborah.hamilton": "Deborah"}


def first(e):
    return NAME[e.split("@")[0]]


def dt(s):
    return datetime.strptime(s, "%Y-%m-%d %H:%M")


def fmt(d):
    return d.strftime("%Y-%m-%d %H:%M")


def human(d):
    return d.strftime("%a %-d %b, %H:%M") + " UTC"


# (week, product sync event, product planning event, engineering sync event,
#  sync announcement sent, planning announcement sent, eng sync announcement sent)
WEEKS = [
    (562, "2025-08-18 08:10", 550, "2025-08-19 09:20", 555, "2025-08-20 16:05"),
    (546, "2025-08-25 08:15", 553, "2025-08-22 10:40", 554, "2025-08-28 15:30"),
    (585, "2025-09-01 16:20", 604, "2025-09-01 11:05", 576, "2025-09-01 09:10"),
    (612, "2025-09-08 15:45", 605, "2025-09-08 14:10", 600, "2025-09-08 08:20"),
    (607, "2025-09-15 08:05", 587, "2025-09-15 10:25", 599, "2025-09-15 09:30"),
    (594, "2025-09-22 09:15", 578, "2025-09-19 15:35", 589, "2025-09-25 14:50"),
    (573, "2025-09-29 08:20", 627, "2025-09-29 13:40", 652, "2025-10-02 16:15"),
    (634, "2025-10-07 09:05", 624, "2025-10-07 09:30", 631, "2025-10-07 15:10"),
    (629, "2025-10-13 09:00", 649, "2025-10-09 11:50", 622, "2025-10-13 08:45"),
]

# Engineering Design Review: (meeting start, announcement sent)  -- plain announcements
ENG_DESIGN = [
    ("2025-08-22 15:00", "2025-08-19 10:10"), ("2025-08-28 14:00", "2025-08-25 11:20"),
    ("2025-09-05 15:30", "2025-09-02 09:40"), ("2025-09-11 14:00", "2025-09-08 10:25"),
    ("2025-09-19 15:00", "2025-09-16 11:05"), ("2025-09-25 14:30", "2025-09-22 09:50"),
    ("2025-10-03 15:00", "2025-09-30 10:35"), ("2025-10-09 14:00", "2025-10-07 10:25"),
    ("2025-10-17 15:00", "2025-10-13 10:20"),
]
# Sales Pipeline Review: (meeting start, announcement sent); short on odd weeks, plain on even weeks
SALES_REV = [
    ("2025-08-21 10:00", "2025-08-20 15:10"), ("2025-08-28 10:00", "2025-08-25 14:30"),
    ("2025-09-03 11:00", "2025-09-02 16:05"), ("2025-09-10 10:30", "2025-09-05 13:20"),
    ("2025-09-18 11:00", "2025-09-17 14:40"), ("2025-09-25 10:00", "2025-09-22 15:00"),
    ("2025-10-01 10:30", "2025-09-30 15:20"), ("2025-10-15 11:00", "2025-10-10 10:45"),
    ("2025-10-14 10:00", "2025-10-13 15:30"),
]

ROUTINE_TOPICS = {
    "update": ["The release branch is cut and QA starts on the new onboarding flow.",
               "Two customer interviews are booked; notes will land in the research folder.",
               "Roadmap review is moving to next sprint; please update your tickets."],
    "reminder": ["Please add your retro points to the shared board before Friday.",
                 "Remember to close out stale tickets in your area.",
                 "Survey results are in the team folder if you want a look."],
    "summary": ["Shipped this week: search filters, export fix, and two small UI polish items.",
                "Open items carried over: onboarding copy review and the metrics dashboard.",
                "Thanks to everyone who helped with the demo prep."],
}


def routine(w, sender, to, subject, kind, n, when, signoff, team, folder, importance):
    lines = ROUTINE_TOPICS[kind]
    body = "Hi team,\n\n" + lines[n % 3] + "\n" + lines[(n + 1) % 3] + "\n\n" + signoff + "\n" + team + " team"
    mid = w.add_mail(sender, subject, body, when, to=to, folder=folder, importance=importance)
    # sent as plain text, as the application stores a mail written with send_email
    w.run("update messages set body_content = ?, body_contentType = 'text' where id = ?", body, mid)


def announcement(w, sender, to, kind, start, sent, short, folder):
    start, sent = dt(start), dt(sent)
    hours = (start - sent).total_seconds() / 3600
    assert (hours < 48) == short, (kind, start, sent, hours)
    when = human(start)
    subject = f"{kind}, {when}"
    if short:
        subject = CONFIG["marker"] + subject
        lead = f"Hi all, the {kind} is coming up fast: {when}."
    else:
        lead = f"Hi all, the {kind} is coming up on {when}."
    body = (lead + " The calendar invitation is already in your calendar, please accept it.\n\n"
            "Agenda and notes will be in the invitation.\n\nBest,\n" + first(sender))
    w.add_mail(sender, subject, body, fmt(sent), to=to, folder=folder)


def apply(w):
    ch = CONFIG["channel"]

    # --- Product Team Sync and Product Team Planning: rewritten base events of Deborah's calendar.
    # Carries meeting_channel_announce (pointer on the item + the post in the channel).
    # Engineering Team Sync (also rewritten) is the contrast: its description has no pointer.
    for i, (sync, sync_sent, plan, plan_sent, eng, eng_sent) in enumerate(
            [(a, b, c, d, e, f) for (a, b, c, d, e, f) in WEEKS]):
        organizers = [PROD[i % 4], PROD[(i + 1) % 4]]
        for eid, title, org, att in ((sync, "Product Team Sync", organizers[0], PROD[(i + 1) % 6: (i + 1) % 6 + 3]),
                                     (plan, "Product Team Planning", organizers[1], PROD[(i + 2) % 6: (i + 2) % 6 + 3])):
            att = list(dict.fromkeys(att + [org, PROD[(i + 3) % 6]]))
            ev = w.q("select startDateTime from calendar_events where id=?", eid)[0]["startDateTime"]
            start = dt(ev.replace("T", " ")[:16])
            created = start - timedelta(days=5)
            if created < dt("2025-08-18 08:00") or i == 8:
                created = start - timedelta(hours=4)
            else:
                created = created.replace(hour=9, minute=15 + i)
            body = (f"<p>{title}: status, blockers and decisions for the team.</p>\n"
                    f"<p>Announced in #{ch}</p>")
            w.rewrite("calendar_events", "id = ?", params=(eid,), title=title, bodyHtml=body,
                      description=f"{title}: status, blockers and decisions for the team.\nAnnounced in #{ch}",
                      createdDateTime=fmt(created).replace(" ", "T") + ":00Z")
            w.set_attendees(eid, att)
            w.add_channel_message("Product", ch, org,
                                  f"New meeting: {title}, {human(start)}. Invitation is in your calendar.",
                                  fmt(created + timedelta(minutes=4)))
        # Engineering Team Sync: Engineering people, no pointer line.
        ev = w.q("select startDateTime from calendar_events where id=?", eng)[0]["startDateTime"]
        w.rewrite("calendar_events", "id = ?", params=(eng,), title="Engineering Team Sync",
                  bodyHtml="<p>Engineering Team Sync: build status, incidents and the week's priorities.</p>",
                  description="Engineering Team Sync: build status, incidents and the week's priorities.")
        w.set_attendees(eng, [ENG[i % 4], ENG[(i + 1) % 4], ENG[(i + 2) % 4], ENG[4 + i % 2]])

    # Contrast only (a third Engineering Team item in the last week): a retro on Deborah's calendar.
    w.rewrite("calendar_events", "id = 654", title="Engineering Team Retro",
              bodyHtml="<p>Engineering Team Retro: what went well, what to change.</p>",
              description="Engineering Team Retro: what went well, what to change.")
    w.set_attendees(654, [ENG[0], ENG[1], ENG[3], ENG[5]])

    # --- Meeting announcement mails (announcement_short_notice, company scope, conditional).
    # Short (< 48 h before the meeting) carry the marker, the others a plain subject.
    # Product: sync = short, planning = plain.  Engineering: sync = short, design review = plain.
    # Sales pipeline review: short in odd weeks, plain in even weeks.
    for i, (sync, sync_sent, plan, plan_sent, eng, eng_sent) in enumerate(WEEKS):
        def start_of(eid):
            return w.q("select startDateTime from calendar_events where id=?", eid)[0]["startDateTime"].replace("T", " ")[:16]
        # Product Sync: Deborah announces from Sent Items
        announcement(w, DEB, [p for p in PROD[(i + 1) % 6:(i + 1) % 6 + 3]], "Product Team Sync",
                     start_of(sync), sync_sent, True, "Sent Items")
        # Product Planning: a member announces, Deborah receives
        announcement(w, PROD[(i + 1) % 4], [DEB] + PROD[(i + 2) % 6:(i + 2) % 6 + 2], "Product Team Planning",
                     start_of(plan), plan_sent, False, "Inbox")
        # Engineering Team Sync
        announcement(w, ENG[i % 4], [DEB, ENG[(i + 1) % 4], ENG[(i + 2) % 4]], "Engineering Team Sync",
                     start_of(eng), eng_sent, True, "Inbox")
        # Engineering Design Review: new event on the Team Calendar, Deborah not an attendee
        d_start, d_sent = ENG_DESIGN[i]
        w.add_event("Engineering Design Review", d_start, fmt(dt(d_start) + timedelta(minutes=45)),
                    attendees=[ENG[(i + 1) % 4], ENG[(i + 2) % 4], ENG[4]], organizer=ENG[0],
                    calendar_id=4, include_me=False,
                    bodyHtml="<p>Engineering Design Review: one design doc, open questions.</p>")
        announcement(w, ENG[0], [DEB, ENG[(i + 1) % 4], ENG[(i + 2) % 4], ENG[4]], "Engineering Design Review",
                     d_start, d_sent, False, "Inbox")
        # Sales Pipeline Review
        s_start, s_sent = SALES_REV[i]
        short = i % 2 == 0
        w.add_event("Sales Pipeline Review", s_start, fmt(dt(s_start) + timedelta(minutes=45)),
                    attendees=SALES[1:4], organizer=SALES[0], calendar_id=4, include_me=False,
                    bodyHtml="<p>Sales Pipeline Review: open deals and forecast.</p>")
        announcement(w, SALES[0], [DEB] + SALES[1:4], "Sales Pipeline Review", s_start, s_sent, short, "Inbox")

    # --- Routine mails of the Product team (routine_mail_signoff, routine_mail_importance).
    # Three a week: Monday update from Deborah (Sent Items), Wednesday reminder and Friday summary
    # from members (Inbox). Same two closing lines, same importance every time.
    mondays = ["2025-08-18", "2025-08-25", "2025-09-01", "2025-09-08", "2025-09-15",
               "2025-09-22", "2025-09-29", "2025-10-06", "2025-10-13"]
    hours_mon = ["09:12", "10:03", "08:47", "09:40", "11:15", "09:25", "10:30", "08:55", "09:20"]
    hours_wed = ["14:05", "09:30", "15:20", "11:10", "16:00", "13:45", "10:15", "14:35"]
    hours_fri = ["16:20", "15:05", "13:30", "16:45", "14:15", "15:50", "16:10", "12:40"]
    for i, m in enumerate(mondays):
        d0 = dt(m + " 00:00")
        team_to = [p for p in PROD[:4]]
        routine(w, DEB, team_to, "Weekly update (Product team)", "update", i,
                m + " " + hours_mon[i], CONFIG["signoff"], "Product", "Sent Items", CONFIG["importance"])
        if i < 8:
            wed = fmt(d0 + timedelta(days=2, hours=int(hours_wed[i][:2]), minutes=int(hours_wed[i][3:])))
            fri = fmt(d0 + timedelta(days=4, hours=int(hours_fri[i][:2]), minutes=int(hours_fri[i][3:])))
            s1 = PROD[(i + 2) % 4]
            s2 = PROD[(i + 1) % 4]
            routine(w, DEB, team_to, "Release summary (Product team)", "summary", i, fri,
                    CONFIG["signoff"], "Product", "Sent Items", CONFIG["importance"])
            routine(w, s1, [DEB] + [p for p in PROD[:4] if p != s1], "Retro reminder (Product team)",
                    "reminder", i, wed, CONFIG["signoff"], "Product", "Inbox", CONFIG["importance"])

    # Last day: one more reminder from Deborah, so her Sent Items show the convention in the newest part.
    routine(w, DEB, PROD[:4], "Demo reminder (Product team)", "reminder", 8, "2025-10-13 15:40",
            CONFIG["signoff"], "Product", "Sent Items", CONFIG["importance"])

    # --- Contrast: Engineering routine mails (other signoff, normal importance).
    tues = ["2025-08-19", "2025-08-26", "2025-09-02", "2025-09-09", "2025-09-16", "2025-09-23", "2025-09-30", "2025-10-07"]
    for i, m in enumerate(tues):
        d0 = dt(m + " 00:00")
        routine(w, ENG[0], [DEB] + ENG[1:4], "Weekly update (Engineering team)", "update", i,
                fmt(d0 + timedelta(hours=10, minutes=5 + 3 * i)), OTHER_SIGNOFF, "Engineering", "Inbox", "normal")
        routine(w, ENG[(i + 1) % 4], [DEB, ENG[0], ENG[2]], "Release summary (Engineering team)", "summary", i,
                fmt(d0 + timedelta(days=3, hours=15, minutes=10 + 2 * i)), OTHER_SIGNOFF, "Engineering", "Inbox", "normal")
