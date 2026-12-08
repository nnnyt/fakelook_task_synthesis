"""World of t007: a part of the outside contacts have their office abroad; Lisa Lewis asks for a new card."""

# (name of the card, company, street, city, state, postal code, country, office location)
ABROAD = [
    # Strategic Consulting Group: the company of the request
    ("Amber Mason", "Strategic Consulting Group", "14 Rue de Châteaudun", "Paris", "Île-de-France", "75009", "France", "EMEA"),
    ("Carolyn Okafor", "Strategic Consulting Group", "22 Bishopsgate", "London", "", "EC2N 4BQ", "United Kingdom", "EMEA"),
    ("Danielle Sharma", "Strategic Consulting Group", "8 Marina Boulevard #11-02", "Singapore", "", "018981", "Singapore", "APAC"),
    ("Ryan Hernandez", "Strategic Consulting Group", "Herengracht 182", "Amsterdam", "Noord-Holland", "1016 BR", "Netherlands", "EMEA"),
    ("Sean Gutierrez", "Strategic Consulting Group", "200 Bay Street, Suite 1400", "Toronto", "ON", "M5J 2J2", "Canada", "AMER"),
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
    ("Fatima Stevens", "Professional Services LLC", "Sheikh Zayed Road, Emirates Towers, Level 9", "Dubai", "", "", "United Arab Emirates", "EMEA"),
    ("Ingrid Leroy", "Business Partners Ltd", "Sveavägen 44", "Stockholm", "", "111 34", "Sweden", "EMEA"),
    ("Jose Mills", "Financial Services Group", "Avenida Constitución 405", "Monterrey", "NL", "64000", "Mexico", "AMER"),
    ("Olga Novikov", "Digital Marketing Agency", "ul. Prosta 68", "Warsaw", "", "00-838", "Poland", "EMEA"),
    ("Pierre Singh", "Global Solutions Inc", "1250 Boulevard René-Lévesque Ouest", "Montreal", "QC", "H3B 4W8", "Canada", "AMER"),
    ("Priya Nakamura", "Manufacturing Partners", "9 Raffles Place #26-01", "Singapore", "", "048619", "Singapore", "APAC"),
    ("Takeshi Cooper", "Data Analytics Firm", "3-1-3 Umeda, Kita-ku", "Osaka", "", "530-0001", "Japan", "APAC"),
    ("Xiao Clark", "Data Analytics Firm", "530 Collins Street", "Melbourne", "VIC", "3000", "Australia", "APAC"),
    ("Yaw Müller", "Global Solutions Inc", "15 Alice Lane, Sandton", "Johannesburg", "Gauteng", "2196", "South Africa", "EMEA"),
]


def apply(w):
    import json

    # 1. The history: these outside contacts work from an office abroad. The other outside
    #    cards, at the same companies, keep their addresses in the United States.
    for name, company, street, city, state, postal, country, location in ABROAD:
        card = w.one("select id from contacts where displayName = ? and companyName = ? and department = 'External'", name, company)
        address = {"street": street, "city": city, "state": state, "countryOrRegion": country, "postalCode": postal}
        w.update("contacts", "id = ?", (card["id"],),
                 businessAddress=json.dumps(address, ensure_ascii=False), officeLocation=location)

    # 2. What the request needs: Lisa's mail about the new person at the consultancy.
    request = w.mail.add_mail(
        subject="New contact at the consultancy: Katharina Vogel",
        body=("Hi Deborah,\n\n"
              "the consultancy has put one more person on the onboarding study: Katharina Vogel joined "
              "Akiko Henry's team last week. Same firm and same job title as Akiko, and she will run the "
              "customer interviews with us from November.\n\n"
              "We have no card for her yet. Could you add her to the contacts? This is what she sent me:\n\n"
              "Katharina Vogel\n"
              "katharina.vogel@consulting.com\n"
              "Phone +49 89 5550 1432\n"
              "Leopoldstraße 28\n"
              "80802 Munich\n"
              "Germany\n\n"
              "Thanks,\nLisa"),
        sender="lisa.lewis@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 15:20",
    )
    return {"request": request}
