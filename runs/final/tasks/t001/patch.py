"""World of t001: the outside people Deborah put into her contacts since August, and Emily's mail about one more."""

KEEPER = "jack.washington@cultivacore.com"

# name, company, job title, mail address, created, extra columns of the card, first part of the note, body of the mail, minutes until the mail
CARDS = [
    ("Henrik Voss", "Tech Innovations LLC", "Solutions Architect", "henrik.voss@techinnovations.io", "2025-08-21 11:05",
     dict(mobilePhone="+1 (512) 555-0117"), "Met at the API partner day.",
     "Henrik Voss, Solutions Architect at Tech Innovations LLC.\nhenrik.voss@techinnovations.io", 4),
    ("Marta Lindqvist", "Healthcare Solutions", "Pilot Program Manager", "marta.lindqvist@healthcaresolutions.com", "2025-09-03 14:12",
     dict(mobilePhone="+1 (617) 555-0163"), "Runs the pilot on their side.",
     "Marta Lindqvist is the Pilot Program Manager at Healthcare Solutions (marta.lindqvist@healthcaresolutions.com). She runs the pilot on their side.", 6),
    ("Carmen Iglesias", "Financial Services Group", "Procurement Lead", "carmen.iglesias@fsgroup.com", "2025-09-09 15:31",
     dict(businessPhones=["+1 (212) 555-0190"],
          businessAddress=dict(street="88 Water St", city="New York", state="NY", postalCode="10005", countryOrRegion="United States")),
     "",
     "Carmen Iglesias, Procurement Lead, Financial Services Group.\ncarmen.iglesias@fsgroup.com, +1 (212) 555-0190", 3),
    ("Devon Achebe", "Healthcare Solutions", "Data Integration Engineer", "devon.achebe@healthcaresolutions.com", "2025-09-17 09:48",
     dict(), "Technical counterpart for the data feed.",
     "Devon Achebe - Data Integration Engineer at Healthcare Solutions. devon.achebe@healthcaresolutions.com", 9),
    ("Oluwaseun Bello", "Creative Design Studio", "UX Research Director", "oluwaseun.bello@creativedesign.studio", "2025-09-25 10:02",
     dict(mobilePhone="+1 (415) 555-0128"), "Intro from Michelle.",
     "Oluwaseun Bello, UX Research Director, Creative Design Studio (oluwaseun.bello@creativedesign.studio).", 5),
    ("Farah Raman", "Healthcare Solutions", "Compliance Officer", "farah.raman@healthcaresolutions.com", "2025-10-02 16:20",
     dict(businessPhones=["+1 (617) 555-0171"]), "",
     "Farah Raman is the Compliance Officer at Healthcare Solutions.\nfarah.raman@healthcaresolutions.com, +1 (617) 555-0171", 2),
    ("Nadia Haddad", "Acme Corp", "Product Partnerships Manager", "nadia.haddad@acmecorp.com", "2025-10-08 13:44",
     dict(), "Follow-up from the roadmap webinar.",
     "Nadia Haddad, Product Partnerships Manager at Acme Corp. nadia.haddad@acmecorp.com", 7),
]


def apply(w):
    # 1. The history: seven cards of outside people that Deborah added herself, each with the mail that followed it.
    for name, company, title, address, created, extra, note, body, minutes in CARDS:
        given, surname = name.split(" ", 1)
        day = created[:10]
        w.contacts.add_contact(name, address, owner=w.me["email"], created=created,
                               givenName=given, surname=surname, companyName=company, jobTitle=title,
                               department="External", personalNotes=(note + " " if note else "") + f"Reported to Jack {day}",
                               **extra)
        sent = w.shift(created.replace(" ", "T") + ":00Z", minutes=minutes)
        w.mail.add_mail(f"New contact: {name}", body, w.me["email"], [KEEPER], sent=sent[:16].replace("T", " "))

    # 2. What the request needs: Emily's mail of 13 October about one more person at Healthcare Solutions.
    request = w.mail.add_mail(
        "Healthcare Solutions pilot: one more person on their side",
        "Hi Deborah,\n\n"
        "Healthcare Solutions have put one more person on the pilot group: Sigrid Solberg, their Clinical Systems Lead. "
        "Her address is sigrid.solberg@healthcaresolutions.com and her mobile is +1 (615) 555-0142. "
        "She works out of the same office as Timothy Black, so the business address on his card is hers as well.\n\n"
        "You will want her in your contacts before the pilot review on the 23rd.\n\n"
        "Emily",
        "emily.bailey@cultivacore.com", [w.me["email"]], sent="2025-10-13 16:20")
    return {"request": request}
