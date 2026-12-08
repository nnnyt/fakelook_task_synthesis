"""World of t045: the cards of outside directors and above carry their own department; announcements in
the channels carry the posting team's name in brackets. Emily Bailey's mail tells Deborah that Kevin
Daniels' company has a new person on the onboarding pilot, who also moves the kickoff."""

# Outside people at director level or above. title None: the card keeps the title it has.
# (name of the card, company, new title, day the card was changed)
DIRECTORS = [
    ("Aisha Li", "Tech Innovations LLC", None, None),
    ("Fatima Stevens", "Professional Services LLC", None, None),
    ("Helen Iyer", "Enterprise Software Co", None, None),
    ("Ivan Robertson", "Healthcare Solutions", None, None),
    ("Jack Guzman", "Creative Design Studio", None, None),
    ("Katherine Rice", "Business Partners Ltd", None, None),
    ("Raymond Simpson", "Data Analytics Firm", None, None),
    ("Roger Olson", "Cloud Services Inc", None, None),
    ("Tatiana Mcdonald", "Manufacturing Partners", None, None),
    ("Valentina Reyes", "Cloud Services Inc", None, None),
    ("William Harrison", "Manufacturing Partners", None, None),
    # promoted since their cards were made
    ("Akiko Müller", "Healthcare Solutions", "VP of Operations", "2025-08-14 10:22"),
    ("Zoe Gray", "Healthcare Solutions", "Head of Procurement", "2025-09-22 15:47"),
    ("Brenda Simmons", "Cloud Services Inc", "Director of Partnerships", "2025-07-09 09:31"),
    ("Chloe Barnes", "Financial Services Group", "Chief Operating Officer", "2025-06-30 13:05"),
    ("Carolyn Okafor", "Strategic Consulting Group", "Vice President, Client Services", "2025-09-02 16:18"),
]

PR, AC = "Product", "All Company"


def mail(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


def apply(w):
    def card(name, company):
        return w.one("select id from contacts where displayName = ? and companyName = ? and department = 'External'",
                     name, company)["id"]

    def post(where, who, time, text, **kw):
        return w.teams.add_channel_message(*where, text, mail(who), time, **kw)

    # ---- 1. The history ----------------------------------------------------------------------

    # Contacts: the cards of outside people at director level or above. Every other outside card
    # keeps its plain department.
    for name, company, title, changed in DIRECTORS:
        columns = {"department": "Key " + "Contact"}
        if title:
            columns["jobTitle"] = title
            columns["lastModifiedDateTime"] = w.iso(changed)
        w.update("contacts", "id = ?", (card(name, company),), **columns)

    # Product/General: announcements of the last days, among the chatter of the channel.
    GEN = (PR, "General")
    post(GEN, "Gabriel Lopez", "2025-10-10 16:50", "the PM-1234 spec is ready for review in the product drive. "
         "please leave your comments by tuesday 14 october, i'll lock it after that.",
         subject="[PRODUCT] PM-1234 spec open for review until Tuesday")
    post(GEN, "Oliver Baker", "2025-10-11 09:15", "from monday 13 october support tickets about onboarding get the new "
         "categories we agreed with CS. if you triage tickets, use those and not the old ones.",
         subject="[PRODUCT] New ticket categories for onboarding from Monday")
    ab = post(GEN, "Michelle Garcia", "2025-10-13 08:20", "decision from friday's review: the onboarding A/B test goes live "
              "on thursday 16 october at 10:00, 50/50 split, two weeks. no changes to the flow after wednesday noon.",
              subject="[PRODUCT] Onboarding A/B test goes live Thursday 16 October")
    post(GEN, "Evelyn Bailey", "2025-10-13 09:05", "great, i'll have the dashboard for it ready by wednesday", reply_to=ab)
    post(GEN, "Richard Bennett", "2025-10-13 11:25", "the admin portal walkthrough with engineering moves from wednesday "
         "to friday 17 october, 13:00, room Juniper. same invite, new time.",
         subject="[PRODUCT] Admin portal walkthrough moved to Friday 17 October")
    post(GEN, "Lucas Wilson", "2025-10-13 16:10", "everyone: Q4 OKR drafts are due this friday, 17 october. one page per "
         "area, in the shared OKR folder. i'll go through them on monday with each of you.",
         subject="[PRODUCT] Q4 OKR drafts due Friday 17 October")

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
    }
    for mid, subject in tagged.items():
        w.update("channel_messages", "id = ? and teamId = 9 and replyToId is null", (mid,), subject=subject)
    ACG = (AC, "General")
    post(ACG, "William Fernandez", "2025-10-01 09:30", "september expense claims are due by friday 10 october. "
         "claims after that go into the november run.", subject="[FINANCE] September expense claims due 10 October")
    post(ACG, "Logan Foster", "2025-10-02 13:10", "the parking garage is closed from 20 to 22 october for resurfacing. "
         "please use the street side those days.", subject="[OPERATIONS] Parking garage closed 20 to 22 October")
    post(ACG, "Richard Wilson", "2025-10-08 10:30", "the product roadmap Q&A is open to everyone this thursday, 9 october, "
         "16:00 in the Atrium. bring your questions about Q4.", subject="[PRODUCT] Roadmap Q&A on Thursday, open to everyone")

    # ---- 2. What the request needs: Emily's mail about the new person on the pilot ------------
    request = w.mail.add_mail(
        subject="New person on the onboarding pilot",
        body=("Hi Deborah,\n\n"
              "Kevin Daniels called this afternoon: his company has handed our onboarding pilot on their side to "
              "Harriet Calloway. She took over their clinical operations group last month; Kevin stays the "
              "project manager for the day-to-day.\n\n"
              "She wants to move the pilot kickoff from Thursday 16 October to Tuesday 21 October, 15:00, so that "
              "she can be there herself. I said yes.\n\n"
              "Could you put her in our contacts and let the team know in Product General, with the new date and "
              "who she is? Most of them have only ever dealt with Kevin.\n\n"
              "Her signature:\n\n"
              "Harriet Calloway\n"
              "Director of Clinical Operations\n"
              "harriet.calloway@hcsolutions.com\n"
              "+1 615 555 0147\n"
              "Nashville, TN\n\n"
              "Thanks,\nEmily"),
        sender="emily.bailey@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 17:40",
    )
    return {"request": request, "kevin": card("Kevin Daniels", "Healthcare Solutions")}
