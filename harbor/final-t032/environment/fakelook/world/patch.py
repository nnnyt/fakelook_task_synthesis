"""World of t032: the topic and project channels of every team space, and Joseph's request for the dashboard launch."""

# The standing topic channels of every team: (team, channel, what it is for, who opened it).
TOPIC = (
    ("Engineering", "incidents", "live incidents, who is on it and the write-up afterwards", "Lucas Ward"),
    ("Engineering", "deployments", "what goes to production and when", "Cameron Wang"),
    ("Engineering", "tech-talk", "papers, tools and ideas worth an hour of reading", "Karen Robinson"),
    ("Engineering", "ship-it", "what shipped this week, with a link to the change", "Amelia Brown"),
    ("Engineering", "Sales", "questions from the sales people that need an engineer", "Michelle Coleman"),
    ("Product", "planning", "quarterly and sprint planning, priorities and trade-offs", "Lucas Wilson"),
    ("Product", "projects", "status of the running work and questions about it", "Michelle Garcia"),
    ("Product", "ship-it", "release dates, launch checklists and what went out", "Oliver Baker"),
    ("Sales", "deals", "help with open deals and pricing questions", "Cameron Bryant"),
    ("Sales", "pipeline", "the weekly pipeline numbers and the forecast", "Elizabeth Foster"),
    ("Sales", "wins", "closed deals and how they were won", "Mary Williams"),
    ("Marketing", "campaigns", "running campaigns, their dates and results", "Joseph Moore"),
    ("Marketing", "content", "drafts, reviews and the editorial calendar", "Caleb Cooper"),
    ("Marketing", "planning", "quarterly marketing plan and budget", "Thomas Mitchell"),
    ("Operations", "planning", "weekly operations plan and staffing", "Ella Rodriguez"),
    ("Operations", "projects", "status of the running operations work", "Owen Walker"),
    ("HR", "HR Announcements", "policy changes and dates everybody in HR must know", "Grace Allen"),
    ("HR", "hiring", "open positions, interviews and offers", "Olivia Anderson"),
    ("HR", "culture", "events, surveys and ideas for a better workplace", "Mark Alexander"),
    ("Finance", "Budget & Planning", "budget rounds and the quarterly forecast", "William Fernandez"),
    ("Finance", "Expenses & Receipts", "questions about expense reports and receipts", "David Washington"),
    ("Finance", "compliance", "audits, controls and deadlines of the regulators", "George Nelson"),
    ("Customer Service", "planning", "shift plans and the weekly support priorities", "Matthew Kelly"),
    ("Customer Service", "projects", "status of the running support work", "Jacob Levy"),
    ("All Company", "Announcements", "company news from leadership and the departments", "Amelia Levy"),
    ("All Company", "wins", "customer wins, shipped work and things worth celebrating", "Elizabeth Foster"),
    ("All Company", "random", "off-topic: lunch plans, pet pictures and finds from the internet", "Olivia Anderson"),
)

# The channels that a team opened for one piece of work with an end:
# (team, channel, what it is for, who opened it, when, the first messages as (sender, time, text)).
ONE_OFF = (
    ("All Company", "benefits-enrollment-project", "questions and deadlines of the 2025 benefits enrollment", "Olivia Anderson",
     "2024-11-04 10:15", (
         ("olivia.anderson", "2024-11-04 10:22", "enrollment for 2025 opens on monday and closes on 29 november. ask anything about the "
          "plans here instead of mailing hr one by one, caleb and i are reading along."),
         ("grace.watson", "2024-11-06 14:03", "is the dental plan the same as this year or do we have to choose again?"),
     )),
    ("All Company", "office-move-project", "dates, seating and logistics of the move to the fourth floor", "Grace Watson",
     "2025-02-11 09:05", (
         ("grace.watson", "2025-02-11 09:12", "the move to the fourth floor is on 14 and 15 march. packing crates arrive the week before; "
          "the seating plan goes up here as soon as facilities has signed it."),
         ("caleb.cooper", "2025-02-12 16:40", "can marketing keep the corner by the kitchen? asking for the plants."),
         ("grace.watson", "2025-03-17 08:31", "everybody is in. missing crates or chairs: tell me here until friday, then this one goes quiet."),
     )),
    ("All Company", "rebrand-project", "roll-out of the new logo, templates and mail signatures", "Caleb Cooper",
     "2025-06-03 13:30", (
         ("caleb.cooper", "2025-06-03 13:41", "new logo and colours go live on 1 july. the slide and document templates are in the drive "
          "from next week, questions about them go here."),
         ("thomas.mitchell", "2025-06-30 17:12", "last call: please switch your mail signature tonight, the old logo comes off the website tomorrow."),
     )),
    ("Product", "atlas-project", "scope, decisions and open questions of Atlas until it ships", "Richard Bennett",
     "2025-04-22 11:00", (
         ("richard.bennett", "2025-04-22 11:08", "atlas gets a place of its own so the decisions stop drowning in planning. scope doc is "
          "pinned in the drive, open questions as threads please."),
         ("lisa.lewis", "2025-04-23 09:26", "first open question from me: do we migrate the saved views or start clean?"),
     )),
    ("Product", "onboarding-redesign-project", "research, designs and rollout of the new onboarding flow", "Deborah Hamilton",
     "2025-08-19 15:20", (
         ("deborah.hamilton", "2025-08-19 15:27", "i set this up for the onboarding redesign: research notes, design reviews and the rollout "
          "plan all go here until the new flow is out for everybody."),
         ("evelyn.bailey", "2025-08-20 10:02", "great. the notes of the first five user sessions are in the drive, summary in the thread."),
     )),
    ("Marketing", "fall-webinars-project", "speakers, dates and promotion of the fall webinar series", "Penelope Alexander",
     "2025-08-26 09:45", ()),
    ("Sales", "crm-migration-project", "cut-over plan and data checks of the move to the new CRM", "Cameron Bryant",
     "2025-05-13 14:10", ()),
)


def apply(w):
    # 1. The history.
    # The topic channels that the teams have had from early on.
    for team, channel, what, who in TOPIC:
        team_id = w.one("select id from teams where displayName = ?", team)["id"]
        w.one("select userId from team_members where teamId = ? and displayName = ?", team_id, who)
        w.update("channels", "teamId = ? and displayName = ?", (team_id, channel),
                 description=f"Purpose: {what} | Owner: {who}")

    # The channels that were opened later for one piece of work, with their first messages.
    for team, channel, what, who, created, posts in ONE_OFF:
        mail = w.one("select email from users where displayName = ?", who)["email"]
        w.teams.add_channel(team, channel, f"Purpose: {what} | Owner: {who}", creator=mail, created=created)
        first = None
        for n, (sender, time, text) in enumerate(posts):
            m = w.teams.add_channel_message(team, channel, text, f"{sender}@cultivacore.com", time,
                                            reply_to=first if n == 1 else None)
            first = first or m

    # 2. What the request needs.
    request = w.mail.add_mail(
        "A place for the Customer Insights Dashboard launch",
        "Hi Deborah,\n\nthe Customer Insights Dashboard goes out on 4 November, and since you lead the launch I am coming to "
        "you with this: my people, the account executives and support are all asking about dates, messaging and the demo "
        "script, each in another chat. Could you open a channel in All Company for the launch, so that the questions and "
        "the updates are in one place until it is out and the first weeks are over? It is for everything around the launch: "
        "the timeline, the messaging, the demo material, and questions from the customer-facing teams.\n\n"
        "And please put a line in the All Company General once it is there, so that people know where to go.\n\n"
        "Thanks,\nJoseph",
        "joseph.moore@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 16:42")
    return {"request": request}
