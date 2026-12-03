"""w04-t3: Lisa Lewis's mail of 13 October that asks Deborah to add Yasmin Haddad, Marek Novak's colleague, to her contacts."""


def apply(w):
    # Marek Novak is an outside card of the world (Acme Corp, added by Deborah on 2025-09-18);
    # the mail names the new person's company only through him.
    w.one("select id from contacts where displayName = 'Marek Novak' and companyName = 'Acme Corp'")
    request = w.mail.add_mail(
        "Enterprise price list: Marek has a colleague for the order",
        "Hi Deborah,\n\n"
        "Marek Novak called me on Friday about the enterprise price list. From here on the order itself is "
        "handled by a colleague of his in the same company; Marek stays on the negotiation, so nothing changes for him.\n\n"
        "Her details:\n"
        "Yasmin Haddad\n"
        "Category Buyer\n"
        "yasmin.haddad@acmecorp.example\n"
        "Mobile +1 (415) 555-0142\n\n"
        "Could you add her to your contacts? The quote will go out from you, and so far you only have Marek.\n\n"
        "Thanks,\nLisa",
        "lisa.lewis@cultivacore.com", [w.me["email"]], sent="2025-10-13 11:10")
    return {"request": request}
