"""World of t007: the cards of outside people, and Caleb's mail about a new person at Cloud Services."""

# Outside cards whose holder gets a director title (base data: 11 'Sales Director' cards only).
PROMOTED = {
    215: "Operations Director",      # Mason Woods, Cloud Services Inc
    153: "Operations Director",      # Akiko Müller, Healthcare Solutions
    166: "Marketing Director",       # Arjun Fischer, Global Solutions Inc
    133: "Managing Director",        # Bruce Ortiz, Acme Corp
    210: "Finance Director",         # Chloe Barnes, Financial Services Group
}


def apply(w):
    # 1. The history: the cards of people at outside companies (department 'External').
    for cid, title in PROMOTED.items():
        w.update("contacts", "id = ? and department = 'External'", (cid,), jobTitle=title)
    outside = w.q("select id, givenName, surname, companyName, jobTitle from contacts where department = 'External' order by id")
    for c in outside:
        columns = {"displayName": f"{c['givenName']} {c['surname']} ({c['companyName']})"}
        if "Director" in c["jobTitle"]:
            columns["department"] = "External - Executive"
        w.update("contacts", "id = ?", (c["id"],), **columns)

    # 2. What the request needs: the mail of a Marketing colleague that asks for the new card.
    request = w.mail.add_mail(
        "New contact at Cloud Services for the webinar series",
        "Hi Deborah,\n\n"
        "Cloud Services have a new Director of Partner Marketing, Naomi Castellanos. She takes over the joint "
        "webinar series on their side from Ingrid, so from now on she is the one we plan the sessions with.\n\n"
        "Could you add her to the contacts so that everybody here has her details?\n\n"
        "Mail: naomi.castellanos@cloudservices.io\n"
        "Mobile: +1 (646) 555-0182\n\n"
        "She works out of the same office as Roger Olson, so the business address on his card is the right one "
        "for her as well.\n\n"
        "Thanks,\nCaleb",
        "caleb.cooper@cultivacore.com",
        ["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 15:42",
    )
    return {"request": request, "roger": 192}
