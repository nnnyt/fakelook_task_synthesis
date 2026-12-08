"""World of t039: how outside people are named in the address book, which outside people have their
office abroad, the outside people Deborah added herself since August; then Gabriel Lopez's mail about
a new person at Professional Services LLC."""
import json

ME = "deborah.hamilton@cultivacore.com"
KEEPER = "owen.walker@cultivacore.com"

# Company cards of outside people whose office is abroad:
# (name of the card, company, street, city, state, postal code, country)
ABROAD = [
    # Professional Services LLC, the company of the request
    ("Carol Schulz", "Professional Services LLC", "22 Bishopsgate", "London", "", "EC2N 4BQ", "United Kingdom"),
    ("Nathan Murray", "Professional Services LLC", "Calle de Serrano 41", "Madrid", "", "28001", "Spain"),
    ("Theresa Thornton", "Professional Services LLC", "8 Marina Boulevard #11-02", "Singapore", "", "018981", "Singapore"),
    ("Fatima Stevens", "Professional Services LLC", "Sheikh Zayed Road, Emirates Towers, Level 9", "Dubai", "", "", "United Arab Emirates"),
    # other companies
    ("Aisha Li", "Tech Innovations LLC", "2-4-1 Marunouchi, Chiyoda-ku", "Tokyo", "", "100-0005", "Japan"),
    ("Ali Lima", "Acme Corp", "Avenida Paulista 1374", "São Paulo", "SP", "01310-100", "Brazil"),
    ("Alice Howard", "Creative Design Studio", "45 Clarence Street", "Sydney", "NSW", "2000", "Australia"),
    ("Andrew Silva", "Cloud Services Inc", "Calle de Alcalá 96", "Madrid", "", "28009", "Spain"),
    ("Brigitte Cook", "Enterprise Software Co", "3 Hardman Square", "Manchester", "", "M3 3EB", "United Kingdom"),
    ("Ingrid Leroy", "Business Partners Ltd", "Sveavägen 44", "Stockholm", "", "111 34", "Sweden"),
    ("Pierre Singh", "Global Solutions Inc", "1250 Boulevard René-Lévesque Ouest", "Montreal", "QC", "H3B 4W8", "Canada"),
    ("Olga Novikov", "Digital Marketing Agency", "ul. Prosta 68", "Warsaw", "", "00-838", "Poland"),
]

# The outside people Deborah added to her contacts herself:
# given name, surname, company, job title, mail address, created, phone columns, business address or None,
# first part of the notes, body of the mail that followed, minutes until that mail
CARDS = [
    ("Tobias", "Brandt", "Professional Services LLC", "Engagement Manager", "tobias.brandt@proservicesllc.com", "2025-08-18 10:42",
     dict(mobilePhone="+49 40 5550 2217"),
     dict(street="Große Elbstraße 145", city="Hamburg", state="", postalCode="22767", countryOrRegion="Germany"),
     "Runs the onboarding study on their side.",
     "Tobias Brandt, Engagement Manager at Professional Services LLC.\ntobias.brandt@proservicesllc.com, +49 40 5550 2217", 5),
    ("Chidi", "Okafor", "Healthcare Solutions", "Clinical Informatics Manager", "chidi.okafor@healthcaresolutions.com", "2025-08-27 15:07",
     dict(businessPhones=["+1 (615) 555-0176"]),
     dict(street="210 Church St", city="Nashville", state="TN", postalCode="37201", countryOrRegion="United States"),
     "",
     "Chidi Okafor is the Clinical Informatics Manager at Healthcare Solutions (chidi.okafor@healthcaresolutions.com). "
     "He sat in on the roadmap preview in August.", 3),
    ("Helena", "Marques", "Professional Services LLC", "Procurement Lead", "helena.marques@proservicesllc.com", "2025-09-03 09:26",
     dict(businessPhones=["+1 (617) 555-0109"]),
     dict(street="100 Federal St", city="Boston", state="MA", postalCode="02110", countryOrRegion="United States"),
     "Signs off the licence extensions.",
     "Helena Marques, Procurement Lead, Professional Services LLC.\nhelena.marques@proservicesllc.com, +1 (617) 555-0109", 8),
    ("Yui", "Tanaka", "Tech Innovations LLC", "Developer Relations Lead", "yui.tanaka@techinnovations.io", "2025-09-11 13:51",
     dict(mobilePhone="+81 3 5550 4471"),
     dict(street="1-9-1 Marunouchi, Chiyoda-ku", city="Tokyo", state="", postalCode="100-0005", countryOrRegion="Japan"),
     "Met at the API partner day.",
     "Yui Tanaka - Developer Relations Lead at Tech Innovations LLC. yui.tanaka@techinnovations.io", 4),
    ("Annika", "Lindqvist", "Professional Services LLC", "Data Protection Officer", "annika.lindqvist@proservicesllc.com", "2025-09-22 16:18",
     dict(businessPhones=["+1 (212) 555-0153"]),
     dict(street="55 Water St", city="New York", state="NY", postalCode="10041", countryOrRegion="United States"),
     "Sent the security questionnaire.",
     "Annika Lindqvist, Data Protection Officer at Professional Services LLC. annika.lindqvist@proservicesllc.com, +1 (212) 555-0153", 6),
    ("Camila", "Reyes", "Professional Services LLC", "Implementation Consultant", "camila.reyes@proservicesllc.com", "2025-09-30 11:33",
     dict(mobilePhone="+52 55 5550 3188"),
     dict(street="Paseo de la Reforma 250", city="Mexico City", state="CDMX", postalCode="06600", countryOrRegion="Mexico"),
     "",
     "Camila Reyes is an Implementation Consultant at Professional Services LLC.\ncamila.reyes@proservicesllc.com, "
     "+52 55 5550 3188. She sets up the data import for the pilot.", 2),
    ("Petra", "Novak", "Creative Design Studio", "Art Director", "petra.novak@creativedesign.studio", "2025-10-07 14:44",
     dict(businessPhones=["+1 (503) 555-0162"]),
     None,
     "Did the mock-ups for the admin portal.",
     "Petra Novak, Art Director at Creative Design Studio. petra.novak@creativedesign.studio, +1 (503) 555-0162", 7),
]


def apply(w):
    # ---- 1. the history -------------------------------------------------------------------------
    # The cards of people at outside companies, in the address book of the whole company.
    w.run("update contacts set displayName = surname || ', ' || givenName where department = 'External'")

    # A part of the outside people work from an office abroad; the others, at the same companies, stay in the US.
    for name, company, street, city, state, postal, country in ABROAD:
        given, surname = name.split(" ", 1)
        card = w.one("select id from contacts where givenName = ? and surname = ? and companyName = ? and department = 'External'",
                     given, surname, company)
        address = {"street": street, "city": city, "state": state, "countryOrRegion": country, "postalCode": postal}
        w.update("contacts", "id = ?", (card["id"],),
                 businessAddress=json.dumps(address, ensure_ascii=False), officeLocation=f"International - {country}")

    # The outside people Deborah added herself, each with the mail that followed it.
    for given, surname, company, title, address, created, phones, office, note, body, minutes in CARDS:
        shown = f"{surname}, {given}"
        extra = dict(phones)
        if office:
            extra["businessAddress"] = office
            if office["countryOrRegion"] != "United States":
                extra["officeLocation"] = f"International - {office['countryOrRegion']}"
        w.contacts.add_contact(shown, address, owner=ME, created=created, givenName=given, surname=surname,
                               companyName=company, jobTitle=title, department="External",
                               personalNotes=(note + " " if note else "") + f"Reported to Owen {created[:10]}", **extra)
        sent = w.shift(created.replace(" ", "T") + ":00Z", minutes=minutes)
        w.mail.add_mail(f"New contact: {shown}", body, ME, [KEEPER], sent=sent[:16].replace("T", " "))

    # ---- 2. what the request needs ---------------------------------------------------------------
    request = w.mail.add_mail(
        "Joana Ferreira from Professional Services LLC",
        "Hi Deborah,\n\n"
        "Professional Services LLC have put one more person on our account: Joana Ferreira. She works from their "
        "Lisbon office and will look after the European rollout, so she is the one to talk to about the pilot sites "
        "there. She would like to be in our contacts before the kickoff next week.\n\n"
        "Her signature:\n"
        "Joana Ferreira\n"
        "Client Success Manager | Professional Services LLC\n"
        "joana.ferreira@proservicesllc.com\n"
        "Phone +351 21 555 0183\n"
        "Avenida da Liberdade 110\n"
        "1250-146 Lisbon\n"
        "Portugal\n\n"
        "Thanks,\nGabriel",
        "gabriel.lopez@cultivacore.com", [ME], sent="2025-10-13 14:50")
    return {"request": request}
