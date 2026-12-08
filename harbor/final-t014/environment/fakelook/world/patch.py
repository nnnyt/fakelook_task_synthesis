"""World of t014: outside contacts abroad, outside contacts who have left their company, the changes
Deborah made to outside cards with their to-do tasks; Luke Thompson's mail about Healthcare Solutions."""
import json

# Outside contacts whose office is abroad:
# (name of the card, company, street, city, state, postal code, country, office location)
ABROAD = [
    # Healthcare Solutions: the company of the request
    ("Akiko Müller", "Healthcare Solutions", "3-2-5 Kitahama, Chuo-ku", "Osaka", "", "541-0041", "Japan", "APAC"),
    ("Ivan Robertson", "Healthcare Solutions", "Keizersgracht 271", "Amsterdam", "Noord-Holland", "1016 ED", "Netherlands", "EMEA"),
    ("Noah Tucker", "Healthcare Solutions", "181 University Avenue, Suite 900", "Toronto", "ON", "M5H 3M7", "Canada", "AMER"),
    ("Zoe Gray", "Healthcare Solutions", "18 Rue de la Part-Dieu", "Lyon", "Auvergne-Rhône-Alpes", "69003", "France", "EMEA"),
    # other companies
    ("Abigail Soto", "Strategic Consulting Group", "Kungsgatan 36", "Stockholm", "", "111 35", "Sweden", "EMEA"),
    ("Adwoa Jackson", "Financial Services Group", "12 Independence Avenue, Ridge", "Accra", "", "", "Ghana", "EMEA"),
    ("Aisha Li", "Tech Innovations LLC", "10 Collyer Quay #18-03", "Singapore", "", "049315", "Singapore", "APAC"),
    ("Ali Lima", "Acme Corp", "Avenida Paulista 1842", "São Paulo", "SP", "01310-200", "Brazil", "AMER"),
    ("Alice Howard", "Creative Design Studio", "60 Margaret Street", "Sydney", "NSW", "2000", "Australia", "APAC"),
    ("Andrew Silva", "Cloud Services Inc", "Calle de Serrano 41", "Madrid", "", "28001", "Spain", "EMEA"),
    ("Arjun Gray", "Enterprise Software Co", "44 Lavelle Road", "Bengaluru", "Karnataka", "560001", "India", "APAC"),
    ("Brigitte Cook", "Enterprise Software Co", "1 Spinningfields", "Manchester", "", "M3 3AP", "United Kingdom", "EMEA"),
    ("Carlos Müller", "Creative Design Studio", "Friedrichstraße 68", "Berlin", "", "10117", "Germany", "EMEA"),
    ("Charles Hernandez", "Business Partners Ltd", "Paseo de la Reforma 296", "Mexico City", "CDMX", "06600", "Mexico", "AMER"),
    ("Ingrid Leroy", "Business Partners Ltd", "52 Rue de la Victoire", "Paris", "Île-de-France", "75009", "France", "EMEA"),
    ("Olga Novikov", "Digital Marketing Agency", "ul. Marszałkowska 89", "Warsaw", "", "00-693", "Poland", "EMEA"),
    ("Pierre Singh", "Global Solutions Inc", "800 Rue du Square-Victoria", "Montreal", "QC", "H4Z 1A1", "Canada", "AMER"),
    ("Takeshi Cooper", "Data Analytics Firm", "1-9-2 Otemachi, Chiyoda-ku", "Tokyo", "", "100-0004", "Japan", "APAC"),
    ("Yaw Müller", "Global Solutions Inc", "24 Fredman Drive, Sandton", "Johannesburg", "Gauteng", "2196", "South Africa", "EMEA"),
]

# Outside contacts who have left their company: (name of the card, company, what the notes say about it, day of the change)
DEPARTED = [
    ("Andrew Medina", "Healthcare Solutions", "Left the company in July 2025; Gloria Simmons looks after his accounts.", "2025-07-08 14:12"),
    ("Ali Simpson", "Digital Marketing Agency", "Left the company at the end of August 2025.", "2025-09-02 09:40"),
    ("Carol Schulz", "Professional Services LLC", "Left the company in September 2025, successor not named yet.", "2025-09-25 16:05"),
    ("Raymond Simpson", "Data Analytics Firm", "Left the company in May 2025.", "2025-05-20 11:30"),
    ("Steven Washington", "Business Partners Ltd", "Left the company in August 2025; Katherine Durand has his projects.", "2025-08-14 10:15"),
    ("Valentina Reyes", "Cloud Services Inc", "Left the company at the end of June 2025.", "2025-07-01 13:45"),
]

# The changes Deborah herself made to outside cards, each with its to-do task:
# (name of the card, company, day and time of the change, when the task was completed, what the task's body says)
MINE = [
    ("Antoine Perry", "Enterprise Software Co", "2025-06-12 10:20", "2025-06-13 15:30", "New mail address: antoine.perry@enterprisesoftware.com"),
    ("Andrew Medina", "Healthcare Solutions", "2025-07-08 14:12", "2025-07-11 15:10", "No longer at Healthcare Solutions."),
    ("Amelie Brown", "Acme Corp", "2025-07-29 09:05", "2025-08-01 15:45", "Now Head of Client Success."),
    ("Timothy Hicks", "Healthcare Solutions", "2025-08-21 11:48", "2025-08-22 15:20", "Moved to the London office, new address on the card."),
    ("Ali Simpson", "Digital Marketing Agency", "2025-09-02 09:40", "2025-09-05 15:05", "No longer at Digital Marketing Agency."),
    ("Gloria Simmons", "Healthcare Solutions", "2025-09-18 16:32", "2025-09-19 15:40", "New phone number: +1 (617) 555-0182"),
    ("Carol Schulz", "Professional Services LLC", "2025-09-25 16:05", "2025-09-26 15:15", "No longer at Professional Services LLC."),
    ("Brenda Simmons", "Cloud Services Inc", "2025-10-02 13:10", None, "New mobile number: +1 (857) 555-0164"),
    ("Mark Petrov", "Tech Innovations LLC", "2025-10-09 10:55", None, "Office moved within Philadelphia, new address on the card."),
]

# The rest of her to-do lists: (list, title, created, completed, important)
OTHER_TASKS = [
    ("Tasks", "Book travel for the customer advisory board", "2025-06-18 08:40", "2025-06-24 12:00", False),
    ("Tasks", "Send the Q3 roadmap summary to Lucas", "2025-07-03 09:15", "2025-07-04 17:20", True),
    ("Tasks", "Collect feedback on the onboarding prototype", "2025-07-22 14:00", "2025-08-05 10:30", False),
    ("Tasks", "Renew the analytics tool licence", "2025-08-11 08:50", "2025-08-12 09:10", False),
    ("Tasks", "Prepare slides for the pricing review", "2025-09-08 10:25", "2025-09-15 18:00", True),
    ("Tasks", "Expense report for September", "2025-09-30 16:45", "2025-10-03 11:00", False),
    ("Tasks", "Read Emily's draft of the release notes", "2025-10-06 09:30", None, False),
    ("Tasks", "Agenda for the Q4 planning offsite", "2025-10-10 15:20", None, True),
    ("CRM updates", "Watch the walkthrough of the new pipeline dashboard", "2025-08-04 09:00", "2025-08-08 16:00", False),
    ("CRM updates", "Read the release notes of the September version", "2025-09-10 09:00", "2025-09-12 14:30", False),
    ("CRM updates", "Try the new duplicate-merge feature", "2025-10-07 09:00", None, False),
    ("Roadmap Q4", "Rank the open requests for the reporting module", "2025-09-22 11:10", None, False),
    ("Roadmap Q4", "Estimate with Engineering: bulk export", "2025-09-29 13:35", None, True),
    ("Roadmap Q4", "Write the one-pager on mobile approvals", "2025-10-08 10:05", None, False),
]


def apply(w):
    def card(name, company):
        return w.one("select * from contacts where displayName = ? and companyName = ? and department = 'External'", name, company)

    def stamp(time):
        return time.replace(" ", "T") + ":00Z"

    # 1. The history.
    # Outside contacts with an office abroad. The other outside cards keep their US addresses.
    for name, company, street, city, state, postal, country, location in ABROAD:
        address = {"street": street, "city": city, "state": state, "countryOrRegion": country, "postalCode": postal}
        w.update("contacts", "id = ?", (card(name, company)["id"],),
                 businessAddress=json.dumps(address, ensure_ascii=False), officeLocation=location)

    # Outside contacts who have left their company.
    for name, company, note, changed in DEPARTED:
        c = card(name, company)
        w.update("contacts", "id = ?", (c["id"],), jobTitle=c["jobTitle"] + " (left)",
                 personalNotes=c["personalNotes"] + ". " + note, lastModifiedDateTime=stamp(changed))

    # What Deborah changed on outside cards besides (three of the cards above are hers too).
    w.update("contacts", "id = ?", (card("Antoine Perry", "Enterprise Software Co")["id"],),
             emailAddresses=json.dumps([{"name": "Antoine Perry", "address": "antoine.perry@enterprisesoftware.com"}]))
    w.update("contacts", "id = ?", (card("Amelie Brown", "Acme Corp")["id"],), jobTitle="Head of Client Success")
    london = {"street": "40 Finsbury Square", "city": "London", "state": "", "countryOrRegion": "United Kingdom", "postalCode": "EC2A 1PX"}
    w.update("contacts", "id = ?", (card("Timothy Hicks", "Healthcare Solutions")["id"],),
             businessAddress=json.dumps(london), officeLocation="EMEA")
    w.update("contacts", "id = ?", (card("Gloria Simmons", "Healthcare Solutions")["id"],),
             businessPhones=json.dumps(["+1 (617) 555-0182"]))
    w.update("contacts", "id = ?", (card("Brenda Simmons", "Cloud Services Inc")["id"],), mobilePhone="+1 (857) 555-0164")
    philadelphia = {"street": "1650 Arch Street, Suite 2100", "city": "Philadelphia", "state": "PA", "countryOrRegion": "United States", "postalCode": "19103"}
    w.update("contacts", "id = ?", (card("Mark Petrov", "Tech Innovations LLC")["id"],), businessAddress=json.dumps(philadelphia))

    # Her to-do lists: the task that followed each of her changes, and her other tasks.
    w.todo.add_list("Tasks", created="2025-06-02 08:00", default=True)
    crm_list = w.todo.add_list("CRM updates", created="2025-08-04 08:55")
    w.todo.add_list("Roadmap Q4", created="2025-09-22 11:00")
    for name, company, changed, done, body in MINE:
        c = card(name, company)
        w.update("contacts", "id = ?", (c["id"],), lastModifiedDateTime=stamp(changed),
                 personalNotes=c["personalNotes"] + f"\nDetails changed {changed[:10]} - CRM task on to-do list")
        w.todo.add_task(f"Update CRM: {name}", list="Tasks", created=w.iso(w.shift(changed, minutes=3))[:16].replace("T", " "),
                        completed=done, important=True, body=body)
    for lst, title, created, done, important in OTHER_TASKS:
        w.todo.add_task(title, list=lst, created=created, completed=done, important=important)

    # 2. What the request needs: Luke's mail about the change at Healthcare Solutions.
    request = w.mail.add_mail(
        subject="Healthcare Solutions: Kevin Daniels has left",
        body=("Hi Deborah,\n\n"
              "news from this morning's pilot call with Healthcare Solutions: Kevin Daniels left the company at "
              "the end of September. Maeve Doyle has taken over the pilot from him. She sits in their Dublin "
              "office, not in Philadelphia.\n\n"
              "Our address book still shows Kevin as the person to talk to there, and Maeve is not in it at all. "
              "Could you bring it up to date? This is her signature:\n\n"
              "Maeve Doyle\n"
              "Project Manager\n"
              "Healthcare Solutions\n"
              "24 Grand Canal Square\n"
              "Dublin 2, D02 A342\n"
              "Ireland\n"
              "Phone +353 1 555 0147\n"
              "maeve.doyle@healthcaresolutions.com\n\n"
              "Thanks,\nLuke"),
        sender="luke.thompson@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 11:25",
    )
    return {"request": request, "kevin": card("Kevin Daniels", "Healthcare Solutions")["id"],
            "gloria": card("Gloria Simmons", "Healthcare Solutions")["id"], "crm_list": crm_list}
