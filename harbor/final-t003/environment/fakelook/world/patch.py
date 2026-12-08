"""t003: the demo day in the Atrium. All Company/General gets a history of withdrawn posts,
announcements and settled question threads; Deborah has a reply with an old time and an open
question thread there, and a mail from Operations that settles the room."""

AC, PR, EN = "All Company", "Product", "Engineering"


def mail(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


def apply(w):
    deleted = []

    def post(team, channel, who, time, text, **kw):
        return w.teams.add_channel_message(team, channel, text, mail(who), time, **kw)

    def gone(team, channel, who, time, text, minutes, **kw):
        """A message that its sender deleted `minutes` later."""
        mid = post(team, channel, who, time, text, **kw)
        deleted.append((mid, w.shift(w.iso(time), minutes=minutes)))      # marked below, after the replies to it
        return mid

    def settled(team, channel, who, time, text, minutes):
        """The first post of a question thread, as it reads after its sender came back to it."""
        t = w.iso(time)
        return post(team, channel, who, time, text, lastModifiedDateTime=w.shift(t, minutes=minutes))

    # ---- 1. the history ---------------------------------------------------------------------
    # Announcements of All Company that exist already: the subject line they carry.
    subjects = {
        # General
        11777: "ACTION | Q1 2026 planning: send in your priorities",
        11399: "FYI | New compliance policy from next month",
        9971: "FYI | Emily joins the new project",
        # Announcements
        5781: "FYI | Benefits change delayed to the next cycle",
        1670: "FYI | Updates to the employee benefits",
        1484: "FYI | Benefits update goes live next week",
        5280: "FYI | IT maintenance next week",
        2334: "FYI | Office renovation: moving back by mid-August",
        6944: "ACTION | All-hands next week: help finalize the agenda",
        1806: "ACTION | Office policy: workspace changes go by request",
        557: "FYI | New office policy rolls out next week",
        5266: "FYI | IT maintenance this weekend",
        1081: "FYI | Leadership call: more cross-team work this quarter",
        3035: "ACTION | All-hands next week: prepare your updates",
        39: "FYI | Org changes: project teams to be consolidated",
        1566: "FYI | Policy rollout: remote collaboration tools",
        # wins
        3534: "FYI | Client feedback on the new feature",
        1958: "FYI | Quota reached for this period",
        4859: "FYI | Client testimonial: hours saved every week",
        3294: "FYI | We hit our quota",
        2357: "FYI | Acme Corp deal closed",
        1645: "FYI | Existing customer expanded their contract",
        59: "FYI | First deal with the new company",
        5341: "FYI | Testimonial: a streamlined workflow",
        3833: "FYI | Contract expansion",
        3787: "FYI | Deal with the new company closed",
        137: "FYI | Shout-out for the db optimization project",
        3434: "FYI | Quota for the period reached",
        4797: "FYI | Deal closed",
        3052: "FYI | Customer extended by 2 years",
    }
    for mid, subject in subjects.items():
        w.update("channel_messages", "id = ? and teamId = 9 and replyToId is null", (mid,), subject=subject)

    g = (AC, "General")
    # Thursday 9 October
    x = gone(*g, "Karen Robinson", "2025-10-09 09:12", "the parking garage will be closed from 20 to 22 October for resurfacing. "
             "please park on the street side those days.", 38, subject="FYI | Parking garage closed 20 to 22 October")
    post(*g, "Thomas Mitchell", "2025-10-09 09:20", "thanks, will take the train those days then.", reply_to=x)
    post(*g, "Karen Robinson", "2025-10-09 09:52", "Removed my post of 09:12 on the parking garage closure. the contractor has not "
         "confirmed the days yet, so please don't plan around them.")
    r1 = settled(*g, "Matthew Taylor", "2025-10-09 15:05", "[RESOLVED] has anyone got the new VPN profile working on a mac? "
                 "mine keeps dropping after a few minutes and i can't stay in a call.", 96)
    post(*g, "Oliver Baker", "2025-10-09 15:20", "you need the profile from the IT portal, the old one was retired on monday.", reply_to=r1)
    post(*g, "Matthew Taylor", "2025-10-09 16:40", "that was it, the portal profile works. thanks oliver!", reply_to=r1)
    # Friday 10 October
    a1 = post(*g, "Elizabeth Foster", "2025-10-10 08:30", "there's a fire drill on Wednesday 15 October at 11:00. please look up "
              "your floor warden on the intranet before then and take the stairs, not the lifts.",
              subject="ACTION | Fire drill on Wednesday 15 October: look up your floor warden")
    post(*g, "Lucas Fernandez", "2025-10-10 08:47", "done. ours is on the 2nd floor list.", reply_to=a1)
    gone(*g, "Nancy Ali", "2025-10-10 15:48", "the new expense form is here: https://intranet.cultivacore.com/forms/expenses-2024", 51)
    r2 = settled(*g, "Caleb Cooper", "2025-10-10 16:50", "[RESOLVED] the badge reader on the 3rd floor side door isn't letting anyone in "
                 "since this morning. who do i report that to?", 3866)
    post(*g, "Owen Walker", "2025-10-10 17:05", "that's us in operations. logging it with the vendor now.", reply_to=r2)
    # Monday 13 October
    post(*g, "Nancy Ali", "2025-10-13 08:05", "Removed my post of 15:48 with the link to the expense form, it pointed to last year's "
         "version. finance will share the right one.")
    post(*g, "Caleb Cooper", "2025-10-13 09:15", "door works again this morning, all good. thanks owen.", reply_to=r2)
    a2 = post(*g, "Mary Williams", "2025-10-13 10:20", "payroll cut-off for October moves from the 22nd to Monday the 20th because of the "
              "bank holiday. nothing to do on your side.", subject="FYI | October payroll cut-off moves to the 20th")
    x = gone(*g, "David Washington", "2025-10-13 11:07", "that also means expense claims are due on the 15th.", 33, reply_to=a2)
    post(*g, "Stephanie Wilson", "2025-10-13 11:15", "the 15th? that's the day after tomorrow, ok.", reply_to=x)
    post(*g, "David Washington", "2025-10-13 11:42", "Removed my post of 11:07 about the expense claim deadline. i mixed up two dates, "
         "claims are due as always.")
    r3 = settled(*g, "Emily Bailey", "2025-10-13 13:30", "[RESOLVED] where do i find the slide template for the all-hands? the one on the "
                 "shared drive still has the old logo.", 92)
    post(*g, "Aria Cooper", "2025-10-13 13:44", "marketing put a new one in the brand folder last week.", reply_to=r3)
    post(*g, "George Nelson", "2025-10-13 14:10", "it's under Brand > Templates > 2025.", reply_to=r3)
    post(*g, "Emily Bailey", "2025-10-13 15:01", "found it there, thanks both!", reply_to=r3)

    # Product: the same two habits; what the team tells its own people has no subject line.
    p = (PR, "General")
    post(*p, "Richard Wilson", "2025-10-13 16:05", "heads up: the sprint review moves to Thursday 16 October at 15:00, same room. "
         "please update the demo list by Wednesday.")
    gone(*p, "Lisa Lewis", "2025-10-13 16:20", "september NPS came in at 31.", 27)
    post(*p, "Lisa Lewis", "2025-10-13 16:48", "Removed my post of 16:20 with the september NPS figure. i read the wrong column, "
         "the checked number follows.")
    post(*p, "Madison Gomez", "2025-10-13 17:10", "heads up, the roadmap doc is frozen from Friday noon. get your edits in before then.")
    r4 = settled(*p, "Evelyn Bailey", "2025-10-13 17:20", "[RESOLVED] does anyone have admin rights on the PM-1234 board? "
                 "i can't move cards since the migration.", 21)
    post(*p, "Gabriel Lopez", "2025-10-13 17:31", "added you as a member just now, try again.", reply_to=r4)
    post(*p, "Evelyn Bailey", "2025-10-13 17:40", "works now, thanks gabriel!", reply_to=r4)

    for mid, when in deleted:
        w.update("channel_messages", "id = ?", (mid,), deletedDateTime=when)

    # Engineering (a team the account cannot open) does both things the same way.
    eng = [r["email"] for r in w.q("select u.email from users u join team_members m on m.userId = u.id "
                                   "where m.teamId = 1 and u.email != 'system@cultivacore.com' order by u.id limit 3")]
    ech = w.one("select displayName from channels where teamId = 1 order by id limit 1")["displayName"]
    add = w.teams.add_channel_message
    add(EN, ech, "the staging freeze starts on the 16th at 18:00.", eng[0], "2025-10-10 09:31",
        deletedDateTime="2025-10-10T10:02:00Z")
    add(EN, ech, "Removed my post of 09:31 about the staging freeze. the start time is not final yet.", eng[0], "2025-10-10 10:03")
    q = add(EN, ech, "[RESOLVED] is the CI runner pool down for anyone else? my jobs have been queued for an hour.", eng[1],
            "2025-10-13 12:10", lastModifiedDateTime="2025-10-13T13:26:00Z")
    add(EN, ech, "one runner host was out of disk. it is back now.", eng[2], "2025-10-13 12:58", reply_to=q)
    add(EN, ech, "jobs are running again, thanks.", eng[1], "2025-10-13 13:25", reply_to=q)

    # ---- 2. what the request needs ----------------------------------------------------------
    question = post(*g, "Deborah Hamilton", "2025-10-09 13:20", "does anyone know who handles bookings for the Atrium these days? "
                    "i need it for the Product demo day on 23 October and the room calendar won't let me reserve more than an hour.")
    post(*g, "Jack Washington", "2025-10-09 13:31", "bookings moved to operations in the summer, i think. grace watson should know.",
         reply_to=question)
    post(*g, "Susan Adams", "2025-10-09 14:02", "same thing happened to me last month, the room calendar caps at one hour. "
         "anything longer has to go through a person.", reply_to=question)
    asked = post(*g, "Mark Clark", "2025-10-10 10:15", "is the product demo day still happening this month? "
                 "would like to block the time for my team.")
    reply = post(*g, "Deborah Hamilton", "2025-10-10 10:42", "yes! demo day is on Thursday 23 October, 11:00 to 12:30 in the Atrium. "
                 "everyone is welcome, no sign-up needed.", reply_to=asked)
    post(*g, "Dorothy Bell", "2025-10-10 10:55", "nice, putting it in the calendar for my team as well.", reply_to=reply)
    request = w.mail.add_mail(
        "Atrium for the demo day",
        "Hi Deborah,\n\n"
        "good news: the Atrium is yours for the Product demo day on Thursday 23 October.\n\n"
        "The 11:00 start that you gave Mark in General will not work, though. Finance has the room from 11:00 to 13:30 "
        "that day. I am holding two slots for you: 09:30 to 11:00 and 14:00 to 15:30. Take the one that does not run into "
        "anything you already have in your own calendar that Thursday. You don't need to come back to me: I will see in "
        "General which one you went with and release the other.\n\n"
        "The room seats 80 and the AV desk is staffed all day.\n\n"
        "Best,\nGrace",
        mail("Grace Watson"), [w.me["email"]], sent="2025-10-13 16:12")
    return {"request": request, "question": question, "reply": reply, "asked": asked, "r1": r1, "r2": r2, "r3": r3, "r4": r4}
