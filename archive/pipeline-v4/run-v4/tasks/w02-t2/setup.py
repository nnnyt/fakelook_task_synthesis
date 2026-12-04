"""w02-t2: Grace Watson's mail of 13 October that introduces Noor Bakshi, Katherine Durand's new colleague at Business Partners, and asks Deborah to add her to her contacts."""


def apply(w):
    # Katherine Durand is a Partner card of the world; her card carries the company name as the address book spells it.
    w.one("select id from contacts where givenName = 'Katherine' and surname = 'Durand' and companyName = 'Business Partners Ltd'")
    request = w.mail.add_mail(
        "Partner onboarding: a second person at Business Partners",
        "Hi Deborah,\n\n"
        "a heads-up from Friday's partner call: Business Partners have put a second person on our joint onboarding "
        "programme. Noor Bakshi joined Katherine Durand's team there last week as Partner Programme Manager and takes "
        "over the day-to-day coordination from now on. Katherine stays our contact for the contract side, so nothing "
        "changes for her.\n\n"
        "You reach Noor at noor.bakshi@businesspartners.example or on her mobile, +1 (312) 555-0178.\n\n"
        "Could you put her into your contacts before the kickoff next Tuesday, 21 October? The agenda will go out "
        "from you, and so far you only have Katherine.\n\n"
        "Thanks,\nGrace",
        "grace.watson@cultivacore.com", [w.me["email"]], sent="2025-10-13 09:40")
    return {"request": request}
