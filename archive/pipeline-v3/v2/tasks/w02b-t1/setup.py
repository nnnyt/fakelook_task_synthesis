def apply(w):
    request = w.add_mail(
        "gabriel.lopez@cultivacore.com",
        "Next Product Planning Session",
        "Hi Deborah,\n\n"
        "Could you set up the next Product Planning Session for Tuesday 21 October? "
        "It needs 2 hours, anywhere between 10:00 and 16:00 UTC, whatever fits around your calendar.\n\n"
        "Please invite Emily Bailey (emily.bailey@cultivacore.com), Oliver Baker (oliver.baker@cultivacore.com) "
        "and Michelle Garcia (michelle.garcia@cultivacore.com). I will be there too (gabriel.lopez@cultivacore.com).\n\n"
        "Thanks,\nGabriel",
        "2025-10-13 15:20",
        to=["deborah.hamilton@cultivacore.com"],
    )
    return {"request": request}
