"""t033: three things before the exec review. Product/planning gets a history of weekly status notes,
corrected messages and team announcements; All Company/General gets announcements of several teams
and, from other teams, status notes and a corrected post. Deborah has a reply in planning with the
wrong day for sprint planning, and Lucas Wilson's mail asks for the fix, a company announcement and
her status."""

PR, AC = "Product", "All Company"
PLANNING, GENERAL = (PR, "planning"), (AC, "General")


def mail(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


def apply(w):
    def post(where, who, time, text, **kw):
        return w.teams.add_channel_message(*where, text, mail(who), time, **kw)

    # ---- 1. the history ---------------------------------------------------------------------

    # Product/planning: every member's weekly notes. The first note of each member opened her own
    # conversation; the later ones answer it. Only the last days are among the newest 50 of the channel.
    starts = {
        "Deborah Hamilton": ("2025-08-25 09:10", "Done: kicked off discovery for the onboarding redesign with design. "
                             "Next: interview plan for the admin portal. Blocked: nothing yet."),
        "Gabriel Lopez": ("2025-08-26 16:40", "Done: PM-1234 backlog cleaned up, 14 stale tickets closed. Next: acceptance "
                          "criteria for the first two epics. Blocked: no access to the analytics workspace."),
        "Oliver Baker": ("2025-08-29 11:05", "Done: pricing page benchmark of five competitors. Next: tagging support tickets "
                         "with CS. Blocked: none."),
        "Lisa Lewis": ("2025-09-01 08:50", "Done: NPS survey for the beta group sent. Next: first read of the answers. "
                       "Blocked: need the beta user list from Gabriel."),
        "Evelyn Bailey": ("2025-09-02 14:15", "Done: onboarding flow wireframes v1. Next: review with design. "
                          "Blocked: nothing."),
        "Emily Bailey": ("2025-09-03 10:30", "Done: usage report for the recommendation engine. Next: release notes draft. "
                         "Blocked: none."),
        "Richard Bennett": ("2025-09-04 17:20", "Done: admin portal requirements v2. Next: walkthrough with engineering. "
                            "Blocked: waiting for the security review slot."),
        "Michelle Garcia": ("2025-09-05 09:45", "Done: market sizing for the admin portal. Next: A/B test design for onboarding. "
                            "Blocked: none."),
        "Madison Gomez": ("2025-09-08 15:00", "Done: competitor teardown of three onboarding flows. Next: metrics plan with "
                          "Evelyn. Blocked: nothing."),
    }
    first = {who: post(PLANNING, who, t, f"Status - {who}\n{text}") for who, (t, text) in starts.items()}

    older = [  # weekly notes of September, older than what the channel list reaches
        ("Deborah Hamilton", "2025-09-12 16:05", "Status: done - interview plan for the admin portal. next - 6 customer interviews. blocked - nothing."),
        ("Gabriel Lopez", "2025-09-15 09:20", "This week: acceptance criteria for epics 1 and 2 are in. Next: epic 3. Blocked: none."),
        ("Lisa Lewis", "2025-09-19 12:10", "Status: first read of the NPS answers shared. next: themes for the beta feedback. blocked: none"),
        ("Oliver Baker", "2025-09-19 17:30", "This week: ticket tagging with CS halfway. Next: finish it. Blocked: none."),
        ("Deborah Hamilton", "2025-09-26 15:40", "Status: done - 6 customer interviews. next - interview synthesis. blocked - none."),
        ("Evelyn Bailey", "2025-09-29 10:00", "Status: wireframes v1 reviewed with design, v2 started. next: finish v2. blocked: nothing."),
        ("Gabriel Lopez", "2025-10-06 09:15", "Status: epic 3 criteria done. next: dependency map for the onboarding updates. blockers: QA capacity."),
        ("Lisa Lewis", "2025-10-06 11:30", "This week: beta feedback themes done. Next: NPS summary. Blocked: none."),
        ("Emily Bailey", "2025-10-03 16:45", "This week: release notes draft out for review. Next: changelog page. Blocked: none."),
        ("Richard Bennett", "2025-10-03 17:10", "Status: walkthrough with engineering done. next: open questions list. blocked: security review moved."),
        ("Michelle Garcia", "2025-10-06 08:40", "Status: A/B test design approved. next: test setup with eng. blocked: none."),
        ("Madison Gomez", "2025-10-06 14:20", "This week: metrics plan agreed with Evelyn. Next: usability test script. Blocked: nothing."),
    ]
    for who, t, text in older:
        post(PLANNING, who, t, text, reply_to=first[who])

    recent = [  # the notes of the last days, among the newest 50 of planning
        ("Deborah Hamilton", "2025-10-10 16:20", "Status: done - interview synthesis for the admin portal, PM-1234 scope agreed with eng. "
         "next - onboarding A/B test readout. blocked - nothing."),
        ("Oliver Baker", "2025-10-10 17:40", "This week: finished the support pain-point tagging with CS. Next: pricing page copy test. "
         "Blocked: waiting on legal for the new terms."),
        ("Gabriel Lopez", "2025-10-13 09:30", "Status: dependency map for the onboarding updates is done. next: QA capacity estimate "
         "with eng. blockers: none."),
        ("Lisa Lewis", "2025-10-13 11:45", "This week: NPS summary from the beta feedback, survey for the in-app tips. Next: metrics "
         "for feature Z. Blocked: dashboard access for the new survey tool."),
        ("Evelyn Bailey", "2025-10-13 15:50", "Status: onboarding wireframes v2 are in design review. next: usability sessions on "
         "thursday. blocked: need 5 more participants from CS."),
    ]
    notes = {who: post(PLANNING, who, t, text, reply_to=first[who]) for who, t, text in recent}

    # Product: messages corrected after posting (existing ones, and one in General).
    corrected = {
        16183: ("[corrected] in terms of impact, I'd say onboarding is a top priority. The last round of user feedback "
                "showed an NPS lift of 12% when improvements were made.", "2025-10-13T18:49:07.512Z"),
        18660: ("[corrected] if it takes 6 weeks, we might still be in jeopardy of losing that client. maybe we can offer "
                "them an interim solution?", "2025-10-13T09:12:44.090Z"),
        18651: ("[corrected] let's finalize the messaging today. i want it ready before wednesday's exec presentation. "
                "who's taking the lead on it?", "2025-10-13T11:20:31.775Z"),
        17698: ("[corrected] just to reiterate, the goal is to improve our next NPS score from the current 22 to at least 35 "
                "after launch. that's a hefty lift.", "2025-10-13T07:31:52.406Z"),
    }
    for mid, (text, when) in corrected.items():
        w.update("channel_messages", "id = ? and teamId = 2", (mid,), bodyContent=text, lastModifiedDateTime=when)

    # Product: announcements to the team.
    post(PLANNING, "Michelle Garcia", "2025-10-10 11:15", "from monday 13 october the PM-1234 board uses the new workflow: "
         "'in review' is gone and cards go straight from 'in progress' to QA. please move your open cards before then.",
         subject="[PRODUCT] PM-1234 board switches to the new workflow on Monday")
    post(PLANNING, "Richard Wilson", "2025-10-13 09:40", "the Q4 roadmap doc is frozen from friday 17 october, 12:00. "
         "get your edits and comments in before then; after that changes go through me.",
         subject="[PRODUCT] Q4 roadmap doc frozen from Friday noon")
    post(PLANNING, "Lucas Wilson", "2025-10-13 15:20", "the exec review moves to wednesday 15 october, 14:00. "
         "i'll build the deck on wednesday morning from what the team has posted.",
         subject="[PRODUCT] Exec review moves to Wednesday 15 October")
    post((PR, "General"), "Madison Gomez", "2025-10-13 14:05", "usability sessions for the onboarding flow run on thursday "
         "16 october. if you have a customer contact who could join, send them to evelyn or me by wednesday.",
         subject="[PRODUCT] Usability sessions on Thursday: customer contacts wanted")

    # All Company: announcements of every team carry the posting team's name.
    tagged = {
        # General
        11777: "[MARKETING] Q1 2026 planning cycle starts: send in your priorities",
        11399: "[ENGINEERING] New compliance policy from next month",
        9971: "[CUSTOMER SERVICE] Emily joins the new project",
        # Announcements
        5781: "[MARKETING] Benefits change delayed to the next cycle",
        1670: "[SALES] Updates to the employee benefits",
        1484: "[HR] Benefits update goes live next week",
        5280: "[HR] IT maintenance next week",
        2334: "[ENGINEERING] Office renovation schedule",
        6944: "[FINANCE] All-hands next week: help finalize the agenda",
        1806: "[MARKETING] Office policy: workspace changes go by request",
        557: "[MARKETING] New office policy rolls out next week",
        5266: "[MARKETING] IT maintenance this weekend",
        1081: "[ENGINEERING] Leadership call: more cross-team work this quarter",
        3035: "[ENGINEERING] All-hands next week: prepare your updates",
        39: "[MARKETING] Org changes: project teams to be consolidated",
        1566: "[ENGINEERING] Policy rollout update from leadership",
    }
    for mid, subject in tagged.items():
        w.update("channel_messages", "id = ? and teamId = 9 and replyToId is null", (mid,), subject=subject)

    post(GENERAL, "William Fernandez", "2025-10-01 09:30", "september expense claims are due by friday 10 october. "
         "claims after that go into the november run.", subject="[FINANCE] September expense claims due 10 October")
    post(GENERAL, "Logan Foster", "2025-10-02 13:10", "the parking garage is closed from 20 to 22 october for resurfacing. "
         "please use the street side those days.", subject="[OPERATIONS] Parking garage closed 20 to 22 October")
    post(GENERAL, "Grace Allen", "2025-10-07 14:00", "open enrolment for next year's benefits closes on friday 31 october. "
         "if you change nothing, your current plan carries over.", subject="[HR] Benefits open enrolment closes 31 October")
    qa = post(GENERAL, "Richard Wilson", "2025-10-08 10:30", "the product roadmap Q&A is open to everyone this thursday, 9 october, "
         "16:00 in the Atrium. bring your questions about Q4.", subject="[PRODUCT] Roadmap Q&A on Thursday, open to everyone")
    # Other teams correct a post by replacing its text and nothing more.
    sales = post(GENERAL, "Mary Williams", "2025-10-09 10:20", "the Q4 pricing sheet is live on the sales drive under Pricing > 2025-Q4. "
         "please quote from it from today; the Q3 sheet is retired.",
         subject="[SALES] Q4 pricing sheet is live", lastModifiedDateTime="2025-10-09T10:41:12.204Z")
    post(GENERAL, "Owen Walker", "2025-10-03 15:25", "the visitor badge desk moves to the ground floor lobby from monday "
         "6 october. please collect your guests there.", subject="[OPERATIONS] Visitor badge desk moves to the lobby",
         lastModifiedDateTime="2025-10-03T15:58:40.913Z")
    # Other teams' weekly notes in the company channel stand on their own.
    post(GENERAL, "David Washington", "2025-10-10 15:05", "Status: september close is done, vendor invoices filed. next: Q4 "
         "budget templates out to team leads. blocked: nothing.")
    post(GENERAL, "Owen Walker", "2025-10-13 10:10", "This week: badge readers on floor 3 replaced, parking contract renewed. "
         "Next: office move checklist. Blocked: waiting on the facilities quote.")

    # ---- 2. what the request needs ----------------------------------------------------------
    # Deborah's answer in her onboarding dependencies conversation, with the day of the other sprint planning.
    wrong = post(PLANNING, "Deborah Hamilton", "2025-10-13 18:55", "thanks all. let's bring the dependency map and the QA "
                 "numbers to sprint planning on thursday 23 october at 10:00 and decide there what waits for the next sprint.",
                 reply_to=16180)
    request = w.mail.add_mail(
        "Before Wednesday's exec review",
        "Hi Deborah,\n\n"
        "three things before the exec review on Wednesday:\n\n"
        "1. In planning you told Gabriel and the others that we take the dependency map to sprint planning on Thursday "
        "the 23rd. That's the admin portal one. Ours is the \"Sprint Planning: Defining Goals and Deliverables\" invite in "
        "the team calendar, so please fix the day in your message before people block the wrong morning.\n\n"
        "2. Sales and Customer Service keep asking when customers get the new onboarding. Please let the whole company "
        "know in All Company General: the redesigned onboarding ships with the 4 November release, and anyone with a "
        "customer who wants early access should send the account name to Gabriel by Friday 17 October.\n\n"
        "3. I'm putting everyone's status into the deck on Wednesday morning, so please put yours up in planning today.\n\n"
        "Thanks,\nLucas",
        mail("Lucas Wilson"), [w.me["email"]], sent="2025-10-13 19:10")
    return {"request": request, "wrong": wrong, "thread": first["Deborah Hamilton"], "gabriel_thread": first["Gabriel Lopez"],
            "last_note": notes["Deborah Hamilton"], "sales": sales, "roadmap_qa": qa}
