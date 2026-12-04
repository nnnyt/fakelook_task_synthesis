"""The world of t007: the cards of people at outside companies, and Caleb Cooper's mail about a new
person at Cloud Services."""

# Outside people whose job changed: contact id, name (to make sure it is the right card), new title.
PROMOTED = [
    (152, "Andrew Silva", "Partnerships Director"),    # Cloud Services Inc
    (170, "Brigitte Cook", "Finance Director"),        # Enterprise Software Co
    (210, "Chloe Barnes", "Operations Director"),      # Financial Services Group
]


def apply(w):
    # ---- 1. The history ----

    # Three outside people have moved up since their cards were made.
    for contact_id, name, title in PROMOTED:
        w.update("contacts", "id = ? and displayName = ? and department = 'External'", (contact_id, name), jobTitle=title)

    # The cards of the people at outside companies, at all 15 companies.
    for c in w.q("select id, givenName, surname, companyName, jobTitle from contacts where department = 'External'"):
        columns = dict(displayName=f"{c['givenName']} {c['surname']} ({c['companyName']})")
        if "Director" in c["jobTitle"]:
            columns["department"] = "External - Executive"
        w.update("contacts", "id = ?", (c["id"],), **columns)

    # ---- 2. What the request needs ----

    request = w.mail.add_mail(
        "New counterpart at Cloud Services for the webinar series",
        "Hi Deborah,\n\n"
        "Cloud Services has a new Marketing Director, Marta Kowalczyk. From now on she is our counterpart for the "
        "joint webinar series, so we will all be writing to her a lot. Could you add her to the contacts, so that "
        "everybody has her details?\n\n"
        "Her address is marta.kowalczyk@cloudservicesinc.com and her direct line is +1 (617) 555-0142. "
        "She works out of the same office as Michael Miller, whom we already have, so the postal address is the one on his card.\n\n"
        "Thanks,\nCaleb",
        sender="caleb.cooper@cultivacore.com", to=[w.me["email"]], sent="2025-10-13 15:40")

    return {"request": request}
