"""The world of t042: Customer Service's reviews and what was sent round for them, the company's weekly series,
outside contacts with offices abroad, and Matthew Kelly's mail about the after-hours support partner."""
import json

D = "@cultivacore.com"
LINE = "Agenda sent by mail."
LOG = "lucas.fernandez" + D


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Reviews of Customer Service's own work, organized by people of the team or by Deborah.
# (title, day, start, end, organizer, other attendees, text, set up on, words of the organizer's mail)
REVIEWS = [
    ("Help Center Search: Design Review", "2025-09-03", "13:00", "13:45", "jacob.levy",
     ["deborah.hamilton", "matthew.kelly", "s.wilson"],
     "The new search of the help center: what it indexes, how results are ranked, and the empty-result page.",
     "2025-08-27 10:15",
     "Hi all,\n\nthree things to decide on Wednesday:\n1. Do we index the community answers or only our own articles?\n"
     "2. Ranking: recency first, or the click data of the last 90 days?\n3. What the empty-result page offers "
     "(contact form, chat, or both).\n\nThe mock-ups are in the team drive under Help Center.\n\nJacob"),
    ("Ticket Routing Rules: Post-Launch Review", "2025-09-17", "15:00", "16:00", "matthew.kelly",
     ["deborah.hamilton", "jacob.levy", "s.wilson", "cameron.wang"],
     "Three weeks with the new routing rules: first-response times per queue and the tickets that bounced.",
     "2025-09-10 09:40",
     "Hello everyone,\n\n1. First-response times per queue since the switch (billing is down from 9h to 4h, "
     "technical is flat).\n2. The 212 tickets that bounced between queues - what they have in common.\n"
     "3. Which rules Cameron's team can change before the holiday peak.\n\nMatthew"),
    ("Support Roadmap Review: Q4", "2025-09-30", "10:00", "11:00", "deborah.hamilton",
     ["matthew.kelly", "jacob.levy", "s.wilson"],
     "What the support tools get in the fourth quarter and what waits until next year.",
     "2025-09-23 14:05",
     "Hi Matthew, Jacob, Stephanie,\n\nfor Tuesday:\n1. The four candidates for Q4: live chat, macros library, "
     "satisfaction survey, partner access to the portal.\n2. What we drop if engineering gets only half the time.\n"
     "3. Who owns each item.\n\nDeborah"),
    ("Live Chat Pilot: Launch Review", "2025-10-08", "14:30", "15:15", "s.wilson",
     ["deborah.hamilton", "matthew.kelly", "jacob.levy"],
     "Go or no-go for the live chat pilot with the first 50 customers.",
     "2025-10-01 11:20",
     "Hi all,\n\n1. The test results of the last two weeks (all blockers closed, two minor issues open).\n"
     "2. Staffing of the chat queue in the first month.\n3. Go or no-go for 13 October.\n\nStephanie"),
    ("Self-Service Returns Help: Design Review", "2025-10-13", "11:15", "12:00", "deborah.hamilton",
     ["jacob.levy", "s.wilson"],
     "The help flow for returns in the portal: the steps, the wording, and where the customer can reach a person.",
     "2025-10-06 16:30",
     "Hi Jacob, Stephanie,\n\n1. The five steps of the flow as they are now.\n2. The wording of the refund "
     "messages.\n3. Where we offer a person instead of the next step.\n\nScreens are in the team drive.\n\nDeborah"),
    ("Support Macros Library: Post-Launch Review", "2025-10-16", "12:00", "12:45", "jacob.levy",
     ["deborah.hamilton", "matthew.kelly", "s.wilson"],
     "Six weeks with the shared macros: which are used, which are edited every time, which go.",
     "2025-10-09 13:50",
     "Hello,\n\n1. Usage of the 48 macros since launch.\n2. The ten that agents rewrite almost every time.\n"
     "3. Which ones we retire.\n\nJacob"),
    ("Satisfaction Survey Redesign: Design Review", "2025-10-20", "10:00", "10:45", "matthew.kelly",
     ["deborah.hamilton", "jacob.levy", "s.wilson"],
     "The new survey after a closed ticket: questions, timing, and how answers reach the agent.",
     "2025-10-10 15:25",
     "Hi all,\n\n1. Two questions instead of six - which two.\n2. Sent at once or after 24 hours.\n"
     "3. Whether the agent sees the answer with the ticket.\n\nMatthew"),
]

# Weekly series newly set up in the last months, in five teams. The last date is the day of the eighth meeting.
# (title, first day, start, end, weekday, last day, organizer, attendees, text)
SERIES = [
    ("Marketing Content Check-in", "2025-08-29", "11:00", "11:30", "friday", "2025-10-17", "caleb.cooper",
     ["lisa.white", "dorothy.bryant", "deborah.hamilton"], "What goes out next week and what is stuck in review."),
    ("Support Escalations Sync", "2025-09-04", "15:00", "15:30", "thursday", "2025-10-23", "matthew.kelly",
     ["jacob.levy", "s.wilson", "deborah.hamilton"], "Open escalations and what product can do about them."),
    ("Design Office Hours", "2025-09-23", "15:00", "15:30", "tuesday", "2025-11-11", "oliver.baker",
     ["lisa.lewis", "gabriel.lopez", "deborah.hamilton"], "Bring a screen or a question."),
    ("Platform Standup", "2025-10-06", "09:00", "09:15", "monday", "2025-11-24", "cameron.wang",
     ["mark.clark", "amelia.brown"], "What is blocked on the platform side."),
    ("Sales Pipeline Check-in", "2025-10-02", "13:00", "13:30", "thursday", "2025-11-20", "stephanie.wilson",
     ["luke.thompson", "mary.williams"], "Open deals and what moved since last week."),
]

# Outside contacts whose office is abroad.
# (name of the card, company, street, city, state, postal code, country, office location)
ABROAD = [
    # Professional Services LLC: the company of the request
    ("Carol Schulz", "Professional Services LLC", "22 Bishopsgate", "London", "", "EC2N 4BQ", "United Kingdom", "EMEA"),
    ("Adam Parker", "Professional Services LLC", "Herengracht 182", "Amsterdam", "Noord-Holland", "1016 BR", "Netherlands", "EMEA"),
    ("Natasha Cox", "Professional Services LLC", "Taunusanlage 8", "Frankfurt am Main", "Hessen", "60329", "Germany", "EMEA"),
    ("Daniel Crawford", "Professional Services LLC", "8 Marina Boulevard #11-02", "Singapore", "", "018981", "Singapore", "APAC"),
    ("Theresa Thornton", "Professional Services LLC", "200 Bay Street, Suite 1400", "Toronto", "ON", "M5J 2J2", "Canada", "AMER"),
    # other companies
    ("Aisha Li", "Tech Innovations LLC", "2-4-1 Marunouchi, Chiyoda-ku", "Tokyo", "", "100-0005", "Japan", "APAC"),
    ("Ali Lima", "Acme Corp", "Avenida Paulista 1374", "São Paulo", "SP", "01310-100", "Brazil", "AMER"),
    ("Alice Howard", "Creative Design Studio", "45 Clarence Street", "Sydney", "NSW", "2000", "Australia", "APAC"),
    ("Amelie Brown", "Acme Corp", "31 Rue de la République", "Lyon", "Auvergne-Rhône-Alpes", "69002", "France", "EMEA"),
    ("Andrew Silva", "Cloud Services Inc", "Calle de Alcalá 96", "Madrid", "", "28009", "Spain", "EMEA"),
    ("Anna Salazar", "Healthcare Solutions", "Paseo de la Reforma 250", "Mexico City", "CDMX", "06600", "Mexico", "AMER"),
    ("Arjun Gray", "Enterprise Software Co", "71 Residency Road", "Bengaluru", "Karnataka", "560025", "India", "APAC"),
    ("Brigitte Cook", "Enterprise Software Co", "3 Hardman Square", "Manchester", "", "M3 3EB", "United Kingdom", "EMEA"),
    ("Carlos Müller", "Creative Design Studio", "Carrer de Pallars 193", "Barcelona", "Catalonia", "08005", "Spain", "EMEA"),
    ("Amber Mason", "Strategic Consulting Group", "14 Rue de Châteaudun", "Paris", "Île-de-France", "75009", "France", "EMEA"),
    ("Ingrid Leroy", "Business Partners Ltd", "Sveavägen 44", "Stockholm", "", "111 34", "Sweden", "EMEA"),
    ("Jose Mills", "Financial Services Group", "Avenida Constitución 405", "Monterrey", "NL", "64000", "Mexico", "AMER"),
    ("Olga Novikov", "Digital Marketing Agency", "ul. Prosta 68", "Warsaw", "", "00-838", "Poland", "EMEA"),
    ("Pierre Singh", "Global Solutions Inc", "1250 Boulevard René-Lévesque Ouest", "Montreal", "QC", "H3B 4W8", "Canada", "AMER"),
    ("Takeshi Cooper", "Data Analytics Firm", "3-1-3 Umeda, Kita-ku", "Osaka", "", "530-0001", "Japan", "APAC"),
    ("Yaw Müller", "Global Solutions Inc", "15 Alice Lane, Sandton", "Johannesburg", "Gauteng", "2196", "South Africa", "EMEA"),
]


def apply(w):
    me = w.me["email"]

    # 1. The history.
    # Customer Service's reviews, each followed minutes after it was set up by the organizer's mail to the people in it.
    reviews, agendas = [], []
    for title, day, start, end, organizer, others, text, created, words in REVIEWS:
        people = _a(others)
        boss = organizer + D
        reviews.append(w.calendar.add_event(
            title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=boss,
            responses={p: "accepted" for p in people}, created=created,
            description=text + "\n\n" + LINE, responseRequested=1, isOnlineMeeting=1))
        agendas.append(w.mail.add_mail("Agenda: " + title, words, boss, people, cc=[LOG],
                        sent=w.shift(created, minutes=3 + len(title) % 6), read=True))

    # Weekly series of five teams, each set up for eight meetings.
    series = []
    for title, day, start, end, weekday, last, organizer, others, text in SERIES:
        people = _a(others)
        series.append(w.calendar.add_event(
            title, f"{day} {start}", f"{day} {end}", attendees=people, organizer=organizer + D,
            responses={p: "accepted" for p in people},
            recurrence={"type": "weekly", "interval": 1, "daysOfWeek": [weekday], "endDate": last},
            description=text, responseRequested=1))
    # The two series of the base data: their rule starts on 14 October, so their first meetings are those of
    # 20 and 15 October; they get these days as their start and end like the others.
    for event, first, last in ((1, "2025-10-20", "2025-12-08"), (4, "2025-10-15", "2025-12-03")):
        row = w.one("select startDateTime, endDateTime from calendar_events where id = ?", event)
        w.update("calendar_events", "id = ?", (event,), startDateTime=first + row["startDateTime"][10:],
                 endDateTime=first + row["endDateTime"][10:])
        w.update("recurrence_rules", "eventId = ?", (event,),
                 range='{"type": "endDate", "startDate": "%s", "endDate": "%s"}' % (first, last))

    # Outside contacts that work from an office abroad. The other outside cards, at the same companies,
    # keep their addresses in the United States.
    for name, company, street, city, state, postal, country, location in ABROAD:
        card = w.one("select id from contacts where displayName = ? and companyName = ? and department = 'External'",
                     name, company)
        address = {"street": street, "city": city, "state": state, "countryOrRegion": country, "postalCode": postal}
        w.update("contacts", "id = ?", (card["id"],),
                 businessAddress=json.dumps(address, ensure_ascii=False), officeLocation=location)

    # 2. What the request needs: Matthew's mail.
    request = w.mail.add_mail(
        "After-hours support partner: three things for you",
        "Hi Deborah,\n\n"
        "the contract with Professional Services LLC is signed: from November their team in Dublin takes our "
        "after-hours tickets. Since the handover runs through the portal routing that you own, could you set up "
        "three things on your side?\n\n"
        "1. Their team lead is Aoife Brennan, Support Operations Lead. Please add her to the contacts: "
        "aoife.brennan@proservicesllc.com, phone +353 1 555 0142, office at 5 Grand Canal Square, Dublin 2, "
        "D02 X285, Ireland.\n\n"
        "2. Before we go live, an 'After-Hours Partner Support: Launch Review' with Jacob Levy, Stephanie Wilson from my team and me: "
        "45 minutes on Friday 24 October, any time between 10:00 and 13:00 UTC that is free in your calendar. "
        "We go through the handover checklist, the escalation path at night, and the go-live date.\n\n"
        "3. A weekly check-in with Aoife, Jacob and me for the handover: 'After-Hours Partner Check-in', Wednesdays "
        "14:00 to 14:30 UTC, the first one on 22 October.\n\n"
        "Thanks,\nMatthew",
        "matthew.kelly" + D, [me], sent="2025-10-13 16:10")
    return {"request": request,
            "series_marketing": series[0], "series_escalations": series[1], "series_design": series[2],
            "series_platform": series[3], "series_sales": series[4],
            "review_chat": reviews[3], "review_returns": reviews[4],
            "agenda_chat": agendas[3], "agenda_returns": agendas[4], "agenda_macros": agendas[5]}
