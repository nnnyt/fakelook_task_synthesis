"""World of t026: how outside people are named in the address book, the outside people Deborah added
herself since August, the meetings with customers of four teams; then Mary Williams's mail about Global Solutions."""

ME = "deborah.hamilton@cultivacore.com"
LEAD = "lucas.wilson@cultivacore.com"
TEAMS = '{"displayName": "Microsoft Teams Meeting"}'

# The outside people Deborah added to her contacts herself:
# name, company, job title, mail address, created, other columns of the card, first part of the notes,
# body of the mail that followed, minutes until that mail
CARDS = [
    ("Tobias Brandt", "Global Solutions Inc", "Integration Architect", "tobias.brandt@globalsolutions.com", "2025-08-19 10:42",
     dict(mobilePhone="+1 (303) 555-0121"), "Technical lead for their reporting pilot.",
     "Tobias Brandt, Integration Architect at Global Solutions Inc.\ntobias.brandt@globalsolutions.com, +1 (303) 555-0121", 5),
    ("Yasmin Okonkwo", "Healthcare Solutions", "Clinical Informatics Manager", "yasmin.okonkwo@healthcaresolutions.com", "2025-08-28 15:07",
     dict(businessPhones=["+1 (615) 555-0176"]), "",
     "Yasmin Okonkwo is the Clinical Informatics Manager at Healthcare Solutions (yasmin.okonkwo@healthcaresolutions.com). "
     "She sat in on the roadmap preview in August.", 3),
    ("Helena Marques", "Global Solutions Inc", "Procurement Manager", "helena.marques@globalsolutions.com", "2025-09-04 09:26",
     dict(businessPhones=["+1 (303) 555-0109"],
          businessAddress=dict(street="1700 Lincoln St", city="Denver", state="CO", postalCode="80203", countryOrRegion="United States")),
     "Signs off the licence extensions.",
     "Helena Marques, Procurement Manager, Global Solutions Inc.\nhelena.marques@globalsolutions.com, +1 (303) 555-0109", 8),
    ("Rohan Deshmukh", "Tech Innovations LLC", "Developer Relations Lead", "rohan.deshmukh@techinnovations.io", "2025-09-12 13:51",
     dict(mobilePhone="+1 (512) 555-0134"), "Met at the API partner day.",
     "Rohan Deshmukh - Developer Relations Lead at Tech Innovations LLC. rohan.deshmukh@techinnovations.io", 4),
    ("Greta Lindahl", "Enterprise Software Co", "Head of Customer Analytics", "greta.lindahl@enterprisesoftware.com", "2025-09-23 16:18",
     dict(), "Asked for the export specification.",
     "Greta Lindahl, Head of Customer Analytics at Enterprise Software Co (greta.lindahl@enterprisesoftware.com).", 6),
    ("Samuel Adeyemi", "Global Solutions Inc", "Business Intelligence Analyst", "samuel.adeyemi@globalsolutions.com", "2025-10-01 11:33",
     dict(mobilePhone="+1 (303) 555-0187"), "",
     "Samuel Adeyemi is a Business Intelligence Analyst at Global Solutions Inc.\nsamuel.adeyemi@globalsolutions.com, "
     "+1 (303) 555-0187. He builds their dashboards on our export.", 2),
    ("Beatriz Navarro", "Financial Services Group", "Vendor Risk Manager", "beatriz.navarro@fsgroup.com", "2025-10-07 14:44",
     dict(businessPhones=["+1 (212) 555-0153"]), "Sent the security questionnaire.",
     "Beatriz Navarro, Vendor Risk Manager at Financial Services Group. beatriz.navarro@fsgroup.com, +1 (212) 555-0153", 7),
]

# The names of the outside guests in the meetings below, as the invitations of colleagues show them.
GUESTS = {
    "ralph.castillo@hotmail.com": "Ralph Castillo", "aisha.li@ibm.com": "Aisha Li", "madison.hicks@accounting.com": "Madison Hicks",
    "christine.nichols@accounting.com": "Christine Nichols", "william.lopez@slack.com": "William Lopez",
    "jessica.lopez@gmail.com": "Jessica Lopez",
}


def apply(w):
    cal = w.calendar.add_event

    # ---- 1. the history -------------------------------------------------------------------------
    # The cards of people at outside companies, in the address book of the whole company.
    w.run("update contacts set displayName = givenName || ' ' || surname || ' (' || companyName || ')' where department = 'External'")

    # The outside people Deborah added herself, each with the mail that followed it.
    for name, company, title, address, created, extra, note, body, minutes in CARDS:
        given, surname = name.split(" ", 1)
        shown = f"{name} ({company})"
        w.contacts.add_contact(shown, address, owner=ME, created=created, givenName=given, surname=surname,
                               companyName=company, jobTitle=title, department="External",
                               personalNotes=(note + " " if note else "") + f"Reported to Lucas {created[:10]}", **extra)
        sent = w.shift(created.replace(" ", "T") + ":00Z", minutes=minutes)
        w.mail.add_mail(f"New contact: {shown}", body, ME, [LEAD], sent=sent[:16].replace("T", " "))

    # The meetings with customers that Sales people set up (48 in the base data).
    w.update("calendar_events", "organizer is not null and organizer not like '{%'", categories='["Customer"]')

    # Meetings with customers since the end of September, set up in Customer Service, Product, Marketing and Sales.
    cal("Quarterly Service Review: Financial Services Group", "2025-10-02 15:00", "2025-10-02 15:45",
        ["ralph.castillo@hotmail.com", "matthew.kelly@cultivacore.com"], organizer="jacob.levy@cultivacore.com",
        responses={"ralph.castillo@hotmail.com": "accepted", "matthew.kelly@cultivacore.com": "accepted"},
        description="Open tickets of the quarter, response times, and Ralph's list of wishes for the support portal.",
        location=TEAMS, categories=["Customer"], responseRequested=1)
    cal("Feedback Round: Global Solutions Inc reporting pilot", "2025-10-08 11:00", "2025-10-08 12:00",
        ["samuel.adeyemi@globalsolutions.com", "tobias.brandt@globalsolutions.com", "gabriel.lopez@cultivacore.com"],
        responses={"samuel.adeyemi@globalsolutions.com": "accepted", "tobias.brandt@globalsolutions.com": "tentative",
                   "gabriel.lopez@cultivacore.com": "accepted"},
        description="Six weeks into the pilot: what Samuel's team uses every day, what they work around, what is missing.",
        location=TEAMS, categories=["Customer"], responseRequested=1)
    cal("Case Study Interview: Tech Innovations LLC", "2025-10-09 13:00", "2025-10-09 13:45",
        [ME, "aisha.li@ibm.com"], organizer="caleb.cooper@cultivacore.com",
        responses={ME: "accepted", "aisha.li@ibm.com": "accepted"},
        description="Aisha tells the story of their first year with the platform, for the website.",
        location='{"displayName": "Room Juniper"}', isOnlineMeeting=0, categories=["Customer"], responseRequested=1)
    cal("Onboarding Check-in: Enterprise Software Co", "2025-10-15 09:30", "2025-10-15 10:00",
        [ME, "madison.hicks@accounting.com"], organizer="s.wilson@cultivacore.com",
        responses={ME: "accepted", "madison.hicks@accounting.com": "accepted"},
        description="Three months after go-live: open support tickets, and Madison's questions on the admin portal.",
        location=TEAMS, categories=["Customer"], responseRequested=1)
    cal("Demo: Olympus Traveltech Union Annual Contract", "2025-10-16 14:00", "2025-10-16 15:00",
        ["william.lopez@slack.com"], organizer="mason.hamilton@cultivacore.com",
        responses={"william.lopez@slack.com": "tentative"},
        description="What the annual contract covers, shown on Olympus Traveltech's own data.",
        location=TEAMS, onlineMeetingProvider="teamsForBusiness", categories=["Customer"], responseRequested=1)
    cal("Roadmap Preview: Healthcare Solutions", "2025-10-17 10:00", "2025-10-17 10:45",
        ["yasmin.okonkwo@healthcaresolutions.com", "emily.bailey@cultivacore.com"],
        responses={"yasmin.okonkwo@healthcaresolutions.com": "accepted", "emily.bailey@cultivacore.com": "accepted"},
        description="Yasmin visits the office. The Q4 items that touch their clinical reports, and what moves to next year.",
        location='{"displayName": "Room Juniper"}', isOnlineMeeting=0, categories=["Customer"], responseRequested=1)
    cal("Contract Review: Quantum Titan Nanotech Inc Implementation Package", "2025-10-20 09:30", "2025-10-20 10:15",
        ["jessica.lopez@gmail.com", "jackson.carter@cultivacore.com"], organizer="matthew.taylor@cultivacore.com",
        responses={"jessica.lopez@gmail.com": "accepted", "jackson.carter@cultivacore.com": "accepted"},
        description="The draft contract for the implementation package, clause by clause.",
        location=TEAMS, onlineMeetingProvider="teamsForBusiness", categories=["Customer"], responseRequested=1)
    cal("Renewal Call: Global Solutions Inc", "2025-10-22 14:00", "2025-10-22 14:30",
        ["christine.nichols@accounting.com", ME], organizer="jacob.levy@cultivacore.com",
        responses={"christine.nichols@accounting.com": "accepted", ME: "tentative"},
        description="Christine's questions on the support level for next year.",
        location=TEAMS, categories=["Customer"], responseRequested=1)
    for address, name in GUESTS.items():
        w.run("update calendar_attendees set name = ? where email = ? and name = email", name, address)

    # Deborah's meetings about a customer with colleagues only.
    cal("Global Solutions pilot: internal prep", "2025-10-07 10:00", "2025-10-07 10:30",
        ["gabriel.lopez@cultivacore.com", "lisa.lewis@cultivacore.com"],
        responses={"gabriel.lopez@cultivacore.com": "accepted", "lisa.lewis@cultivacore.com": "accepted"},
        description="Which questions we put to the pilot users tomorrow, and who takes the minutes.",
        location=TEAMS, responseRequested=1)
    cal("Healthcare Solutions roadmap preview: dry run", "2025-10-16 11:30", "2025-10-16 12:00",
        ["emily.bailey@cultivacore.com"], responses={"emily.bailey@cultivacore.com": "accepted"},
        description="Once through Friday's slides; Emily plays the customer.", responseRequested=1)

    # ---- 2. what the request needs ---------------------------------------------------------------
    request = w.mail.add_mail(
        "Global Solutions: new owner for the reporting rollout",
        "Hi Deborah,\n\n"
        "Global Solutions have a new owner for the reporting rollout on their side: Mira Lindholm, their Head of Data "
        "Platforms. She started this month and all product questions go through her from now on. You can reach her at "
        "mira.lindholm@globalsolutions.com, mobile +1 (303) 555-0148.\n\n"
        "Mira asked for a half-hour intro call with you on where the reporting module is heading. She can do Monday "
        "20 October between 13:00 and 16:00 UTC. Could you set that up wherever you are free in that window, with her "
        "and with me on the invitation? You will want her in your contacts as well.\n\n"
        "Thanks,\nMary",
        "mary.williams@cultivacore.com", [ME], sent="2025-10-13 15:40")
    return {"request": request}
