"""World of t038: the channels and the taken-down posts of All Company, and Lucas's request about the ideas portal pilot."""

AC, PR = "All Company", "Product"


def mail_of(w, name):
    return w.one("select email from users where displayName = ?", name)["email"]


def apply(w):
    deleted = []

    def gone(mid, time):
        """Marks a message as deleted by its sender at `time` (after the replies to it were written)."""
        deleted.append((mid, w.iso(time)))

    # 1. The history.

    # The standing topic channels of All Company get the line that every channel of the team carries,
    # each with another person of the team.
    for channel, who, what in (
        ("Announcements", "Amelia Levy", "company news from leadership and the departments"),
        ("wins", "Elizabeth Foster", "customer wins, shipped work and things worth celebrating"),
        ("random", "Thomas Mitchell", "off-topic: lunch plans, pet pictures and finds from the internet"),
    ):
        w.update("channels", "teamId = 9 and displayName = ?", (channel,), description=f"Contact: {who} - {what}")

    # The channels that All Company opened for one piece of work with an end, with their first messages
    # (the first one by the person the line names).
    one_off = (
        ("benefits-enrollment-project", "Olivia Anderson", "questions and deadlines of the 2025 benefits enrollment",
         "2024-11-04 10:15", (
             ("Olivia Anderson", "2024-11-04 10:22", "enrollment for 2025 opens on monday and closes on 29 november. ask anything "
              "about the plans here instead of mailing hr one by one, caleb and i are reading along."),
             ("Grace Watson", "2024-11-06 14:03", "is the dental plan the same as this year or do we have to choose again?"),
         )),
        ("office-move-project", "Grace Watson", "dates, seating and logistics of the move to the fourth floor",
         "2025-02-11 09:05", (
             ("Grace Watson", "2025-02-11 09:12", "the move to the fourth floor is on 14 and 15 march. packing crates arrive the week "
              "before; the seating plan goes up here as soon as facilities has signed it."),
             ("Caleb Cooper", "2025-02-12 16:40", "can marketing keep the corner by the kitchen? asking for the plants."),
         )),
        ("rebrand-project", "Caleb Cooper", "roll-out of the new logo, templates and mail signatures",
         "2025-06-03 13:30", (
             ("Caleb Cooper", "2025-06-03 13:41", "new logo and colours go live on 1 july. the slide and document templates are in "
              "the drive from next week, questions about them go here."),
             ("Thomas Mitchell", "2025-06-30 17:12", "last call: please switch your mail signature tonight, the old logo comes off "
              "the website tomorrow."),
         )),
        ("volunteer-day-project", "Ella Rodriguez", "sign-ups, transport and sites of the autumn volunteer day",
         "2025-08-27 11:40", (
             ("Ella Rodriguez", "2025-08-27 11:52", "volunteer day is on 26 september, three sites to choose from. buses, t-shirts "
              "and the sign-up sheet will all be here."),
             ("Susan Adams", "2025-08-28 09:15", "put me down for the river clean-up please!"),
         )),
    )
    for channel, who, what, created, posts in one_off:
        w.teams.add_channel(AC, channel, f"Contact: {who} - {what}", creator=mail_of(w, who), created=created)
        first = None
        for n, (sender, time, text) in enumerate(posts):
            m = w.teams.add_channel_message(AC, channel, text, mail_of(w, sender), time, reply_to=first if n else None)
            first = first or m

    # Product: its channels and its one-off channel carry free text and a plain name (another team).
    for channel, text in (("planning", "Quarterly and sprint planning for the product team."),
                          ("projects", "Running product work and questions about it"),
                          ("ship-it", "Release dates and what went out")):
        w.update("channels", "teamId = 2 and displayName = ?", (channel,), description=text)
    w.teams.add_channel(PR, "Atlas Launch", "Everything for the Atlas launch until it ships.",
                        creator=mail_of(w, "Richard Bennett"), created="2025-04-22 11:00")
    w.teams.add_channel_message(PR, "Atlas Launch", "atlas gets a place of its own so the decisions stop drowning in planning. "
                                "open questions as threads please.", mail_of(w, "Richard Bennett"), "2025-04-22 11:08")

    # All Company General: posts that their senders took down, each followed by a post of the sender
    # that says what was taken back; replies to the deleted posts stay.
    def post(text, who, time, reply_to=None):
        return w.teams.add_channel_message(AC, "General", text, mail_of(w, who), time, reply_to=reply_to)

    m = post("the q4 all-hands is on thursday 23 october at 15:00 in the atrium, invites follow this week.",
             "Karen Robinson", "2025-09-29 09:14")
    post("blocked it in my calendar, thanks karen", "Jack Washington", "2025-09-29 09:40", reply_to=m)
    gone(m, "2025-09-29 11:02")
    post("Withdrawn: the date and room of the q4 all-hands. it is not fixed yet, the invite will come from the ceo's office.",
         "Karen Robinson", "2025-09-29 11:04")

    m = post("good news: the limit for team dinners goes up to $60 per person from october.", "Nancy Ali", "2025-10-03 13:25")
    gone(m, "2025-10-03 16:47")
    post("Withdrawn: the $60 team dinner limit. finance has not signed it off, until then the old limit stays.",
         "Nancy Ali", "2025-10-03 16:49")

    m = post("from monday the support hotline is 555-0142, please update your signatures and the customer templates.",
             "Matthew Kelly", "2025-10-07 08:31")
    post("done for the sales templates", "Cameron Bryant", "2025-10-07 10:12", reply_to=m)
    gone(m, "2025-10-07 14:20")
    post("Withdrawn: the new support hotline number. the switch-over is later than planned, keep the old number for now.",
         "Matthew Kelly", "2025-10-07 14:22")

    m = post("the parking garage is closed 20-24 october, request a lot b permit here: https://facilities.cultivacore.com/permits",
             "Grace Watson", "2025-10-09 10:05")
    gone(m, "2025-10-09 12:58")
    post("Withdrawn: the garage closure dates and the permit link from this morning. the contractor moved the works, "
         "new dates once they confirm.", "Grace Watson", "2025-10-09 13:01")

    # Product General: a post that its sender took down without a word; the reply to it stays.
    m = w.teams.add_channel_message(PR, "General", "release 2.4 code freeze moves to thursday 16 october, qa starts friday morning.",
                                    mail_of(w, "Lisa Lewis"), "2025-10-13 10:05")
    w.teams.add_channel_message(PR, "General", "ok, moving the QA sign-off to friday then", mail_of(w, "Oliver Baker"),
                                "2025-10-13 10:21", reply_to=m)
    gone(m, "2025-10-13 11:30")

    # 2. What the request needs.
    # Deborah's post in All Company General with the dates, the figure and the link, and the replies to it.
    portal = post("hi all, the ideas portal pilot opens on 3 november! every team gets 20 votes for the first round. "
                  "sign up your team by 24 october here: https://ideas.cultivacore.com/pilot-signup",
                  "Deborah Hamilton", "2025-10-10 14:20")
    post("HR is in, great idea", "Mark Alexander", "2025-10-10 15:02", reply_to=portal)
    post("signed sales up. 20 votes will go fast :)", "Cameron Bryant", "2025-10-13 09:10", reply_to=portal)
    # Her draft of the same plan in Product General, which stays.
    draft = w.teams.add_channel_message(
        PR, "General", "ideas portal pilot, draft plan: start 3 november, 20 votes per team in the first round. "
        "shout if that clashes with your roadmap work.", w.me["email"], "2025-10-13 08:47")

    for mid, when in deleted:
        w.update("channel_messages", "id = ?", (mid,), deletedDateTime=when)

    request = w.mail.add_mail(
        "Ideas portal pilot",
        "Hi Deborah,\n\n"
        "your post about the ideas portal pilot in All Company General went out before leadership has agreed on it: neither the "
        "3 November start nor the 20 votes per team are approved yet, and people are already signing their teams up through "
        "the link. Please take that post down. The draft in Product General can stay, everyone there knows it is a draft.\n\n"
        "Since the pilot will involve every team, it should also get a channel of its own in All Company, so that the questions "
        "and the sign-ups land there instead of in General once the plan is final. You run the pilot, so please open it.\n\n"
        "Thanks,\nLucas",
        "lucas.wilson@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 17:05")
    return {"request": request, "portal": portal, "draft": draft}
