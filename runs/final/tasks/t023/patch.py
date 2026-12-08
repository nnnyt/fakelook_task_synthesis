"""World of t023: outside directors and outside offices abroad on the contact cards; Olivia Anderson (HR) asks for a new card."""

# Outside people who hold a director's post. title None: the card keeps the title it has.
# (name of the card, company, title)
DIRECTORS = [
    ("Aisha Li", "Tech Innovations LLC", None),
    ("Fatima Stevens", "Professional Services LLC", None),
    ("Helen Iyer", "Enterprise Software Co", None),
    ("Ivan Robertson", "Healthcare Solutions", None),
    ("Jack Guzman", "Creative Design Studio", None),
    ("Katherine Rice", "Business Partners Ltd", None),
    ("Raymond Simpson", "Data Analytics Firm", None),
    ("Roger Olson", "Cloud Services Inc", None),
    ("Tatiana Mcdonald", "Manufacturing Partners", None),
    ("Valentina Reyes", "Cloud Services Inc", None),
    ("William Harrison", "Manufacturing Partners", None),
    # promoted since their cards were made
    ("Thomas Davis", "Professional Services LLC", "Director of Business Development"),
    ("Brenda Simmons", "Cloud Services Inc", "Director of Partnerships"),
    ("Chloe Barnes", "Financial Services Group", "Director of Operations"),
]

# Outside people whose office is abroad.
# (name of the card, company, street, city, state, postal code, country, day the card was changed)
ABROAD = [
    # Professional Services LLC: the company of the request
    ("Adam Parker", "Professional Services LLC", "200 Bay Street, Suite 1400", "Toronto", "ON", "M5J 2J2", "Canada", "2025-06-18 14:42"),
    ("Carol Schulz", "Professional Services LLC", "14 Rue de Châteaudun", "Paris", "Île-de-France", "75009", "France", "2025-09-03 09:17"),
    ("Ralph Woods", "Professional Services LLC", "8 Marina Boulevard #11-02", "Singapore", "", "018981", "Singapore", "2025-07-29 16:05"),
    ("Theresa Thornton", "Professional Services LLC", "Herengracht 182", "Amsterdam", "Noord-Holland", "1016 BR", "Netherlands", "2025-08-21 11:33"),
    ("Thomas Davis", "Professional Services LLC", "22 Bishopsgate", "London", "", "EC2N 4BQ", "United Kingdom", "2025-09-24 10:08"),
    # other companies
    ("Aisha Li", "Tech Innovations LLC", "2-4-1 Marunouchi, Chiyoda-ku", "Tokyo", "", "100-0005", "Japan", "2025-05-27 08:51"),
    ("Akiko Müller", "Healthcare Solutions", "Leopoldstraße 28", "Munich", "Bavaria", "80802", "Germany", "2025-07-08 13:26"),
    ("Ali Lima", "Acme Corp", "Avenida Paulista 1374", "São Paulo", "SP", "01310-100", "Brazil", "2025-06-05 15:40"),
    ("Alice Howard", "Creative Design Studio", "530 Collins Street", "Melbourne", "VIC", "3000", "Australia", "2025-08-12 09:02"),
    ("Andrew Silva", "Cloud Services Inc", "Calle de Alcalá 96", "Madrid", "", "28009", "Spain", "2025-09-16 17:21"),
    ("Anna Salazar", "Healthcare Solutions", "Paseo de la Reforma 250", "Mexico City", "CDMX", "06600", "Mexico", "2025-07-17 10:47"),
    ("Arjun Gray", "Enterprise Software Co", "71 Residency Road", "Bengaluru", "Karnataka", "560025", "India", "2025-10-02 12:14"),
    ("Brigitte Cook", "Enterprise Software Co", "3 Hardman Square", "Manchester", "", "M3 3EB", "United Kingdom", "2025-06-24 11:09"),
    ("Jack Guzman", "Creative Design Studio", "Carrer de Pallars 193", "Barcelona", "Catalonia", "08005", "Spain", "2025-08-05 14:30"),
    ("Olga Novikov", "Digital Marketing Agency", "ul. Prosta 68", "Warsaw", "", "00-838", "Poland", "2025-09-09 08:38"),
    ("Pierre Singh", "Global Solutions Inc", "1250 Boulevard René-Lévesque Ouest", "Montreal", "QC", "H3B 4W8", "Canada", "2025-05-14 16:55"),
    ("Raymond Simpson", "Data Analytics Firm", "45 Clarence Street", "Sydney", "NSW", "2000", "Australia", "2025-07-23 09:44"),
    ("Takeshi Cooper", "Data Analytics Firm", "3-1-3 Umeda, Kita-ku", "Osaka", "", "530-0001", "Japan", "2025-10-07 13:03"),
]

# Days on which the cards of the promoted people were changed.
PROMOTED = {"Thomas Davis": "2025-09-24 10:08", "Brenda Simmons": "2025-08-27 15:12", "Chloe Barnes": "2025-07-02 10:26"}


def apply(w):
    import json

    def card(name, company):
        return w.one("select id from contacts where displayName = ? and companyName = ? and department like 'External%'",
                     name, company)["id"]

    # 1. The history: the cards of the outside directors, and the cards of the outside people
    #    who work from an office abroad. All other outside cards stay as they are.
    for name, company, title in DIRECTORS:
        columns = {"department": "External - " + "Executive"}
        if title:
            columns["jobTitle"] = title
            columns["lastModifiedDateTime"] = w.iso(PROMOTED[name])
        w.update("contacts", "id = ?", (card(name, company),), **columns)

    for name, company, street, city, state, postal, country, changed in ABROAD:
        address = {"street": street, "city": city, "state": state, "countryOrRegion": country, "postalCode": postal}
        w.update("contacts", "id = ?", (card(name, company),),
                 businessAddress=json.dumps(address, ensure_ascii=False),
                 officeLocation="International - " + country,
                 lastModifiedDateTime=w.iso(changed))

    # 2. What the request needs: Olivia's mail about the new person at the coaching provider.
    request = w.mail.add_mail(
        subject="New contact at our coaching provider: Siobhan Kearney",
        body=("Hi Deborah,\n\n"
              "news on the coaching programme for the product managers: Nathan Murray's firm has put "
              "Siobhan Kearney in charge of it. She joined them this month and runs the programme from "
              "their side from now on; Nathan stays our consultant for the sessions themselves. You will "
              "plan the pilot for your group with her in November.\n\n"
              "We have no card for her yet. Could you add her to the contacts? This is the signature "
              "of her first mail to me:\n\n"
              "Siobhan Kearney\n"
              "Director of Learning Programmes\n"
              "siobhan.kearney@proservices-llc.com\n"
              "Phone +353 1 555 0182\n"
              "40 Mespil Road\n"
              "Dublin, D04 C2N4\n"
              "Ireland\n\n"
              "Thanks,\nOlivia"),
        sender="olivia.anderson@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 11:35",
    )
    return {"request": request}
