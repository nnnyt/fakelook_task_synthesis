# World w01 (Marketing). The five conventions are the VALUES below; everything else is shared by the twins.
# a: Cheers, / low / "Urgent: " / guests low / :05 :35.   b: Regards, / high / "Short notice: " / guests high / :10 :40.
from datetime import datetime, timedelta

VALUES = dict(
    signoff="Regards,",              # routine_mail_signoff (team: Marketing)
    routine_importance="high",       # routine_mail_importance (company)
    urgent_prefix="Short notice: ",       # announcement_short_notice (team: Marketing)
    guest_importance="high",         # meeting_external_importance (team: Marketing)
    offset=10,                       # meeting_start_offset (company): minutes after :00 / :30
)

MKT = ["caleb.cooper", "dorothy.bryant", "lisa.white", "penelope.alexander", "aria.cooper", "thomas.mitchell", "joseph.moore"]
SALES = ["matthew.taylor", "stephanie.wilson", "mason.hamilton", "mary.williams", "luke.thompson", "ethan.coleman"]
ENG = ["jackson.carter", "amelia.brown", "mark.peterson", "mark.clark", "karen.robinson", "cameron.wang"]
PRODUCT = ["gabriel.lopez", "richard.bennett", "emily.bailey", "lisa.lewis", "oliver.baker", "michelle.garcia"]
MKT_GUESTS = [("stephanie.wilson", "Sales"), ("richard.bennett", "Product"), ("amelia.brown", "Engineering"),
              ("mason.hamilton", "Sales"), ("emily.bailey", "Product"), ("mark.peterson", "Engineering"),
              ("mary.williams", "Sales"), ("lisa.lewis", "Product")]
WEEKS = [datetime(2025, 8, 18) + timedelta(days=7 * i) for i in range(8)]
HOURS = [9, 10, 11, 13, 14, 15, 16]
ROOMS = ["Room 2", "Room 4", "Video call", "Room 3", "Studio", "Video call"]
TOPICS = ["the autumn campaign", "newsletter drafts", "the webinar series", "social calendar", "the brand refresh",
          "partner co-marketing", "landing page tests", "the case study pipeline"]
SALES_TOPICS = ["open deals", "the Q4 pipeline", "renewals", "forecast changes"]
ENG_TOPICS = ["the release branch", "on-call handover", "tech debt", "the migration plan"]


def e(x):
    return x + "@cultivacore.com"


def fmt(dt):
    return dt.strftime("%Y-%m-%d %H:%M")


def day(dt):
    return dt.strftime("%a %-d %b")


def clock(dt):
    return dt.strftime("%H:%M")


def apply(w):
    V = VALUES
    off = V["offset"]

    def start_of(d, k, hour_shift=0):
        hour = HOURS[(k * 3 + hour_shift) % len(HOURS)]
        minute = (0 if k % 2 == 0 else 30) + off
        return d.replace(hour=hour, minute=minute)

    def meeting(title, start, minutes, organizer, attendees, body, room, importance="normal"):
        end = start + timedelta(minutes=minutes)
        loc = '{"displayName": "%s", "locationType": "default"}' % room
        return w.add_event(title, fmt(start), fmt(end), attendees=[e(a) for a in attendees], organizer=e(organizer),
                           include_me=False, importance=importance, location=loc, bodyHtml=body,
                           description=body, isOnlineMeeting=1 if "Video" in room else 0)

    def announce(team_tag, title, start, sender, to, urgent, k, prefix_ok, topic):
        """The mail that tells the attendees about the meeting. Urgent: sent the day before; else 3 to 5 days before."""
        if urgent:
            sent = (start - timedelta(days=1)).replace(hour=[9, 11, 14, 16, 10][k % 5], minute=[12, 40, 5, 27, 51][k % 5])
            lead = "Tomorrow, %s, %s UTC: %s" % (day(start), clock(start), title)
        else:
            ahead = 3 + k % 2                      # Mon-Fri meetings are announced Mon-Fri of a working week
            if start.weekday() > 0:
                ahead = min(ahead, start.weekday())
            sent = (start - timedelta(days=ahead)).replace(hour=[10, 15, 9, 13, 16][k % 5], minute=[22, 8, 47, 31, 14][k % 5])
            lead = "Coming up: %s, %s UTC, %s" % (day(start), clock(start), title)
        subject = "%s%s %s meeting on %s at %s" % (prefix_ok if urgent else "", team_tag, title.split(" ", 1)[1] if title.startswith(team_tag.strip("[]")) else title, day(start), clock(start))
        body = "%s. We will go through %s.<br><br>Please bring your updates.<br><br>Thanks,<br>%s" % (lead, topic, w.person(e(sender))["displayName"].split()[0])
        if sent >= datetime(2025, 10, 14):
            return
        w.add_mail(e(sender), subject, body, fmt(sent), to=[e(t) for t in to if t != sender])

    # ---- Marketing: six regular meetings a week, each with its announcement -------------------------------------
    # slot: (weekday, title, guest, urgent)
    # meeting_start_offset (all start :05/:35 or :10/:40), meeting_external_importance (guest -> importance, members only -> normal),
    # announcement_short_notice (day-before announcements carry the prefix, earlier ones do not).
    def mkt_week(i, monday, only_first=False):
        slots = [(0, "Marketing Planning", True, False),
                 (1, "Marketing Sync", False, True),
                 (2, "Marketing Campaign Review", True, True),
                 (3, "Marketing Sync", False, False),
                 (3 if i % 2 else 4, "Marketing Campaign Review", True, False),
                 (4, "Marketing Planning", False, True)]
        if only_first:
            slots = slots[:1]
        for s, (wd, title, guest, urgent) in enumerate(slots):
            k = i * 6 + s
            d = monday + timedelta(days=wd)
            start = start_of(d, k, hour_shift=s)
            org = MKT[[0, 1, 2, 3, 0, 2][(s + i) % 6]]
            pool = [m for m in MKT[:6] if m != org]
            n = 2 + (k % 2)
            members = [pool[(k + j) % len(pool)] for j in range(n)]
            topic = TOPICS[k % len(TOPICS)]
            if guest:
                g, team = MKT_GUESTS[k % len(MKT_GUESTS)]
                body = "<p>Agenda: %s and open actions.</p><p>Guest from %s: %s joins for this one.</p>" % (topic, team, w.person(e(g))["displayName"])
                att = members + [g]
                imp = V["guest_importance"]
            else:
                body = "<p>Agenda: %s and open actions.</p><p>Attending: the team only.</p>" % topic
                att = members
                imp = "normal"
            meeting(title, start, [30, 45, 60, 45][k % 4], org, att, body, ROOMS[k % len(ROOMS)], imp)
            announce("[Marketing]", title, start, org, [org] + att, urgent, k, V["urgent_prefix"], topic)

    for i, monday in enumerate(WEEKS):
        mkt_week(i, monday)
    mkt_week(8, datetime(2025, 10, 13), only_first=True)

    # ---- Sales and Engineering: one regular meeting a week; same start rule, ordinary importance, plain subjects ---
    # meeting_start_offset (company), and the contrast of meeting_external_importance / announcement_short_notice.
    for i, monday in enumerate(WEEKS):
        for t, (title, tag, org, people, guests, topics, wd) in enumerate([
                ("Sales Pipeline Sync", "[Sales]", "matthew.taylor", SALES[1:], PRODUCT, SALES_TOPICS, [2, 1, 3, 2, 3, 1, 2, 3][i]),
                ("Engineering Sync", "[Engineering]", "jackson.carter", ENG[1:], PRODUCT[2:] + PRODUCT[:2], ENG_TOPICS, [1, 3, 2, 1, 2, 3, 1, 2][i])]):
            k = 60 + i * 2 + t
            start = start_of(monday + timedelta(days=wd), k)
            members = [people[(i + j) % len(people)] for j in range(3)]
            g = guests[(i + t) % len(guests)]
            topic = topics[(i + t) % len(topics)]
            body = "<p>Agenda: %s.</p><p>Guest from Product: %s joins for this one.</p>" % (topic, w.person(e(g))["displayName"])
            meeting(title, start, [30, 45][(i + t) % 2], org, members + [g], body, ROOMS[(k + 1) % len(ROOMS)])
            # announced the day before, with a plain subject: the Marketing rule does not apply here
            sent = (start - timedelta(days=1)).replace(hour=[10, 14, 16][(i + t) % 3], minute=[18, 35, 2][(i + t) % 3])
            sub = "%s %s meeting on %s at %s" % (tag, title.split(" ", 1)[1], day(start), clock(start))
            text = "Tomorrow, %s, %s UTC: %s. We will go through %s.<br><br>Please bring your updates.<br><br>Thanks,<br>%s" % (
                day(start), clock(start), title, topic, w.person(e(org))["displayName"].split()[0])
            w.add_mail(e(org), sub, text, fmt(sent), to=[e(x) for x in members + [g]])

    # ---- Routine mails ------------------------------------------------------------------------------------------
    # routine_mail_signoff (Marketing ends with the sign-off and "Marketing team"; others end with a person's thanks),
    # routine_mail_importance (every team's routine mails carry the importance).
    def routine(tag, kind, sender, members, sent, lines, closing, k):
        subject = "%s %s" % (tag, kind)
        body = "Hi all,<br><br>" + "<br>".join("- " + l for l in lines) + "<br><br>" + closing
        w.add_mail(e(sender), subject, body, fmt(sent), to=[e(m) for m in members if m != sender], importance=V["routine_importance"])

    UPD = ["Newsletter goes out on Thursday.", "Two new blog posts are in review.", "Webinar registrations passed 300.",
           "Budget check-in moves to next week.", "Please update the shared content calendar.", "Brand assets folder was cleaned up.",
           "Agency invoice approved.", "Survey results are in the drive."]
    mondays = WEEKS + [datetime(2025, 10, 13)]
    for i, monday in enumerate(mondays):
        a = UPD[i % 8]
        b = UPD[(i + 3) % 8]
        c = UPD[(i + 5) % 8]
        lead = ["caleb.cooper", "caleb.cooper", "dorothy.bryant"][i % 3]
        close = V["signoff"] + "<br>Marketing team"
        routine("[Marketing team]", "Weekly update", lead, MKT[:6], monday.replace(hour=[8, 9, 10][i % 3], minute=[15, 40, 5][i % 3]),
                [a, b, c][: 2 + i % 2], close, i)
        if i < 8:
            routine("[Marketing team]", "Reminder: %s" % ["submit campaign briefs", "log your hours", "review the content calendar", "send agenda items",
                                                          "update the asset tracker", "confirm event staffing", "check your drafts", "approve the newsletter"][i],
                    ["dorothy.bryant", "lisa.white", "penelope.alexander"][i % 3], MKT[:6],
                    (monday + timedelta(days=2)).replace(hour=[11, 14, 9, 16][i % 4], minute=[20, 3, 55, 31][i % 4]), [b], close, i)
            routine("[Marketing team]", "Summary of the week", ["penelope.alexander", "aria.cooper"][i % 2], MKT[:6],
                    (monday + timedelta(days=4)).replace(hour=[15, 16, 13][i % 3], minute=[45, 12, 28][i % 3]), [c, a, b][: 2 + (i + 1) % 2], close, i)
        # other teams: routine mails of their own, ordinary closing, same importance
        for tag, who, ppl, thanks in [("[Sales team]", "matthew.taylor", SALES, "Thanks,<br>Matthew"), ("[Engineering team]", "jackson.carter", ENG, "Thanks,<br>Jackson")]:
            routine(tag, "Weekly update", who, ppl, monday.replace(hour=[9, 11, 8][i % 3], minute=[30, 7, 50][i % 3]),
                    ["Pipeline review is on the calendar." if "Sales" in tag else "Release notes are in the wiki.", UPD[(i + 1) % 8].replace("Newsletter", "Report")][: 1 + i % 2 + 1], thanks, i)
