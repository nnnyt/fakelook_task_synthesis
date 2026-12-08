"""World of t033: Product's weekly status notes in their own channel, messages that were corrected after
posting, announcements with their subject lines; and what Deborah still owes the channels on 14 October."""

PR, AC, EN = "Product", "All Company", "Engineering"
WEEKS = {38: "2025-09-15", 39: "2025-09-22", 40: "2025-09-29", 41: "2025-10-06", 42: "2025-10-13"}

# Who writes status notes: (name, style, the first week, weeks left out, work items from the first week on, what blocks).
# The work of week i is items[i]; what comes next is items[i + 1].
NOTES = [
    ("Gabriel Lopez", 0, 38, (),
     ["first field list for the intake form", "intake form pilot with support", "triage rules for incoming requests",
      "dependency map for PM-1234", "impact check for the PM-1234 cuts", "QA plan for the onboarding updates"],
     {39: "support has not named a pilot group yet", 41: "need QA capacity numbers from engineering"}),
    ("Richard Bennett", 1, 38, (),
     ["competitor pricing scan", "pricing page test plan", "pricing page test launch", "first read of the pricing test",
      "feature Y / feature Z cut proposal", "exec summary of the cuts"],
     {40: "waiting for legal to approve the test copy", 42: "need final testing data before i can close the proposal"}),
    ("Emily Bailey", 2, 38, (),
     ["interview guide for the onboarding study", "recruiting for the onboarding interviews", "first six onboarding interviews",
      "interview synthesis", "design availability for quick onboarding fixes", "prototype review with design"],
     {39: "only four of ten participants confirmed so far"}),
    ("Lisa Lewis", 0, 38, (),
     ["NPS survey setup", "NPS survey sent to the beta cohort", "NPS readout for september", "feature Z usage pull",
      "summary of the beta feedback themes", "benchmarks for the retention review"],
     {41: "analytics export is late"}),
    ("Oliver Baker", 1, 38, (40,),
     ["support pain point review", "draft of the creative sprint proposal", "holiday", "timeline estimates with the dev team",
      "phased rollout proposal for the UI changes", "messaging draft for the feature cuts"],
     {41: "dev team estimates only cover two of the three phases"}),
    ("Michelle Garcia", 2, 38, (),
     ["A/B test design for onboarding tooltips", "A/B test launch", "mid-test check of the onboarding A/B test",
      "A/B test results deck", "impact data for the onboarding features", "launch metrics slides for the exec presentation"],
     {40: "sample size is behind plan, test runs one more week"}),
    ("Evelyn Bailey", 0, 38, (41,),
     ["client demo script", "dependency list for feature Y", "admin portal beta account list", "customer conference",
      "risk note on feature Y for the client demo", "engagement stats for past onboarding tweaks"],
     {42: "no admin rights on the PM-1234 board since the migration"}),
    ("Madison Gomez", 1, 40, (),
     ["retention dashboard walkthrough", "30 day retention pull", "interim options for the at-risk client",
      "customer call notes for the retention case"],
     {41: "no access to the billing data yet"}),
]
MINE = ["Q4 roadmap themes collected from the leads", "prioritisation workshop for the Q4 roadmap", "Q4 roadmap outline",
        "feedback round on the Q4 roadmap outline", "Q4 roadmap draft"]
MINE_BLOCKED = {40: "beta terms are with legal, no answer yet", 41: "still waiting on legal for the beta terms"}


def mail(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


def note(style, week, done, nxt, blocked):
    if style == 0:
        return f"Week {week}: done - {done}. next - {nxt}. blocked - {blocked or 'nothing'}."
    if style == 1:
        return f"Week {week} - finished: {done}; up next: {nxt}; " + (f"blocked: {blocked}" if blocked else "no blockers")
    return f"Week {week}: {done} is done, {nxt} comes next. " + (f"What blocks me: {blocked}." if blocked else "Nothing in the way.")


def apply(w):
    def post(team, channel, who, time, text, **kw):
        return w.teams.add_channel_message(team, channel, text, mail(who), time, **kw)

    # ---- 1. the history ---------------------------------------------------------------------
    # Product: the channel of the weekly status notes, since the middle of September.
    w.teams.add_channel(PR, "weekly-status", "what everyone finished this week, what comes next, what is in the way",
                        creator=mail("Lucas Wilson"), created="2025-09-12 10:20")
    writers = [(name, style, first, skip, items, blocked) for name, style, first, skip, items, blocked in NOTES]
    writers.append(("Deborah Hamilton", 0, 38, (42,), MINE, MINE_BLOCKED))
    roots = {}
    for week, monday in WEEKS.items():
        for i, (name, style, first, skip, items, blocked) in enumerate(writers):
            if week < first or week in skip:
                continue
            k = week - first
            minutes = (i * 47 + week * 53) % 400
            late = week < 42 and (i + week) % 4 == 0                  # some write on Tuesday
            time = w.shift(w.iso(f"{monday} 08:20"), minutes=minutes, days=1 if late else 0)
            text = note(style, week, items[k], items[k + 1], blocked.get(week))
            if name not in roots:
                roots[name] = post(PR, "weekly-status", name, time, f"Status - {name}\n{text}")
            else:
                post(PR, "weekly-status", name, time, text, reply_to=roots[name])

    # Product / planning, 10 to 13 October: messages that were corrected after posting, announcements, plain talk.
    p = (PR, "planning")
    c2 = post(*p, "Evelyn Bailey", "2025-10-10 16:50", "[corrected] the admin portal beta has 42 accounts on the list, 31 of them active "
              "in the last two weeks. does anyone know who owns the other eleven?", lastModifiedDateTime="2025-10-10T17:22:09.580Z")
    post(*p, "Richard Wilson", "2025-10-10 16:20", "the roadmap doc is frozen from friday 17 october, noon. get your edits in "
         "before then, after that changes go through lucas.", subject="[PRODUCT] Roadmap doc frozen from Friday 17 October")
    c3 = post(*p, "Richard Bennett", "2025-10-13 09:22", "[corrected] sprint review moves to thursday 16 october at 15:30, same room. "
              "please update the demo list by wednesday noon.", subject="[PRODUCT] Sprint review moves to Thursday",
              lastModifiedDateTime="2025-10-13T09:48:26.915Z")
    # Two answers in threads that exist: 16180 (Deborah asks Gabriel for the dependencies), 16201 (the user insights for onboarding).
    post(*p, "Gabriel Lopez", "2025-10-13 13:12", "[corrected] the dependency map is here: "
         "https://drive.cultivacore.com/product/pm-1234/dependencies-v2 . three of the onboarding items hang on QA.",
         reply_to=16180, lastModifiedDateTime="2025-10-13T13:29:44.207Z")
    c4 = post(*p, "Emily Bailey", "2025-10-13 14:41", "[corrected] the onboarding survey went to 1,180 users, 23% have answered so far. "
              "reminder goes out on wednesday.", reply_to=16201, lastModifiedDateTime="2025-10-13T15:07:52.036Z")
    # Product / General: one more of each.
    g = (PR, "General")
    post(*g, "Lisa Lewis", "2025-10-13 13:20", "[corrected] the beta feedback export is in the shared drive under Product > Research > 2025-10, "
         "214 rows. shout if a column is unclear.", lastModifiedDateTime="2025-10-13T13:52:18.644Z")
    post(*g, "Lucas Wilson", "2025-10-13 16:30", "from next week the product review is on wednesdays at 09:30, not on thursdays. "
         "the invite follows today.", subject="[PRODUCT] Product review moves to Wednesdays")

    # All Company: the announcements that exist already get the subject line they carry (the team of the writer).
    subjects = {
        # General
        11777: "Q1 2026 planning: send in your priorities", 11399: "New compliance policy from next month",
        9971: "Emily joins the new project",
        # Announcements
        5781: "Benefits change delayed to the next cycle", 1670: "Updates to the employee benefits",
        1484: "Benefits update goes live next week", 5280: "IT maintenance next week",
        2334: "Office renovation: moving back by mid-August", 6944: "All-hands next week: help finalize the agenda",
        1806: "Office policy: workspace changes go by request", 557: "New office policy rolls out next week",
        5266: "IT maintenance this weekend", 1081: "Leadership call: more cross-team work this quarter",
        3035: "All-hands next week: prepare your updates", 39: "Org changes: project teams to be consolidated",
        1566: "Policy rollout: remote collaboration tools",
    }
    for mid, topic in subjects.items():
        dept = w.one("select u.department from channel_messages m join users u on u.id = m.fromUserId where m.id = ?", mid)["department"]
        w.update("channel_messages", "id = ? and teamId = 9 and replyToId is null", (mid,), subject=f"[{dept.upper()}] {topic}")

    # All Company / Announcements, September and October.
    a = (AC, "Announcements")
    post(*a, "George Nelson", "2025-09-12 09:14", "expense reports for q3 are due by friday 26 september. anything that comes in later "
         "moves to the october run. the form is the same as last quarter.", subject="[FINANCE] Q3 expense reports due 26 September")
    x = post(*a, "Lucas Wilson", "2025-09-23 11:05", "the admin portal beta opens on monday 6 october for the first 40 customer accounts. "
             "if a customer asks you about it, send them to their account manager.", subject="[PRODUCT] Admin portal beta opens 6 October")
    post(*a, "Mary Williams", "2025-09-23 11:32", "good to know, two of mine have been asking.", reply_to=x)
    post(*a, "Daniel Hall", "2025-09-29 08:40", "Facilities status 29 Sep: finished - new badge readers on floor 1 and 2. next - floor 3. "
         "open - the vendor still owes us twelve readers.")
    drill = post(*a, "Owen Walker", "2025-09-30 13:48", "the fire drill for the main building is on wednesday 22 october at 11:00. "
                 "assembly point is the car park behind the east entrance, wardens please be there ten minutes early.",
                 subject="[OPERATIONS] Fire drill for the main building", lastModifiedDateTime="2025-09-30T16:20:11.837Z")
    post(*a, "Lily Lopez", "2025-09-30 16:44", "thanks for changing the date in your post owen, the 15th would have clashed with "
         "the all-hands. moved it in my calendar.", reply_to=drill)
    post(*a, "Emily Bailey", "2025-10-02 10:15", "we are looking for ten colleagues who talk to customers every week for a one hour "
         "interview about onboarding. sign-up closes on friday 10 october, the list is on the intranet under Product > Research.",
         subject="[PRODUCT] Onboarding interviews: sign up by 10 October")
    post(*a, "Daniel Hall", "2025-10-06 08:35", "Facilities status 6 Oct: finished - badge readers on floor 3. next - the meeting room "
         "screens on floor 2. open - docking stations are on back order.")
    y = post(*a, "Olivia Anderson", "2025-10-09 14:26", "open enrolment for next year's benefits runs from 20 to 31 october. "
             "you will get a mail with your personal link on the 20th.", subject="[HR] Open enrolment 20 to 31 October")
    post(*a, "Thomas Mitchell", "2025-10-09 14:50", "thanks olivia. is the dental plan changing?", reply_to=y)
    post(*a, "Olivia Anderson", "2025-10-09 15:02", "no, same as this year.", reply_to=y)
    post(*a, "Daniel Hall", "2025-10-13 08:45", "Facilities status 13 Oct: finished - three of five meeting room screens on floor 2. "
         "next - the other two. open - still no docking stations.")

    # Engineering (a team the account cannot open): notes of the week as posts of their own, a corrected post as it is.
    eng = [r["email"] for r in w.q("select u.email from users u join team_members m on m.userId = u.id "
                                   "where m.teamId = 1 and u.email != 'system@cultivacore.com' order by u.id limit 3")]
    add = w.teams.add_channel_message
    add(EN, "General", "Status 6 Oct: done - runner pool moved to the new hosts. next - cache cleanup. blocked - nothing.", eng[0], "2025-10-06 09:10")
    add(EN, "General", "Status 6 Oct: done - login service load test. next - fix the two slow queries. blocked - waiting for a staging slot.", eng[1], "2025-10-06 09:42")
    add(EN, "General", "Status 13 Oct: done - cache cleanup. next - upgrade of the build images. blocked - nothing.", eng[0], "2025-10-13 09:05")
    add(EN, "General", "Status 13 Oct: done - both slow queries fixed. next - index review. blocked - nothing.", eng[1], "2025-10-13 09:30")
    add(EN, "General", "the staging freeze starts on thursday 16 october at 18:00 and ends on monday morning.", eng[2], "2025-10-10 10:03",
        subject="[ENGINEERING] Staging freeze from 16 October", lastModifiedDateTime="2025-10-10T10:41:27.318Z")

    # ---- 2. what the request needs ----------------------------------------------------------
    # Deborah's answer in planning with the wrong day (the session is calendar event 635), and Michelle's mail.
    asked = post(*p, "Madison Gomez", "2025-10-10 18:38", "which day is the q4 roadmap planning session again? i need to book a customer call around it.")
    target = post(*p, "Deborah Hamilton", "2025-10-10 18:47", "it's on tuesday the 21st, 13:45 to 15:00. aria and stephanie are joining "
                  "from outside product, so we start on time.", reply_to=asked)
    post(*p, "Madison Gomez", "2025-10-10 19:02", "thanks, then i'll put my customer call on the monday.", reply_to=asked)
    request = w.mail.add_mail(
        "Three things still open for the channels",
        "Hi Deborah,\n\n"
        "three small things that are still open on your side after Friday:\n\n"
        "1. In planning you answered Madison that the Q4 roadmap planning session is on Tuesday the 21st. That is not the day "
        "of the invite in our calendars, and Madison has already put a customer call on the wrong afternoon because of it. "
        "The time you gave is right. Could you put your post right?\n\n"
        "2. We agreed on Friday that from Monday 3 November the other departments send their feature requests through the "
        "intake form (https://intranet.cultivacore.com/product/feature-intake) and no longer by mail to single PMs. Gabriel "
        "goes through the form every Tuesday. Nobody outside Product knows this yet. Could you tell the whole company in the "
        "Announcements channel?\n\n"
        "3. Lucas reads the team's weekly status notes on Tuesday morning, and yours for this week is the only one missing.\n\n"
        "Thanks,\nMichelle",
        mail("Michelle Garcia"), [w.me["email"]], sent="2025-10-13 16:48")
    return {"request": request, "target": target, "asked": asked, "root": roots["Deborah Hamilton"],
            "c2": c2, "c3": c3, "c4": c4, "drill": drill}
