def apply(w):
    request = w.add_mail(
        "gabriel.lopez@cultivacore.com",
        "Next Product Planning Session",
        "Hi Deborah,\n\n"
        "Could you set up our next Product Planning Session for Tuesday 21 October? Any slot between "
        "10:00 and 16:00 UTC works for me, as long as it fits around your other meetings. It needs two hours.\n\n"
        "Please invite Richard Bennett, Emily Bailey, Oliver Baker and Lisa Lewis, and send them the agenda by mail:\n"
        "1. Scope for the Q4 candidates\n"
        "2. Backlog grooming for the admin portal\n"
        "3. Estimates and owners\n\n"
        "Thanks,\nGabriel",
        "2025-10-13 15:20",
        to=["deborah.hamilton@cultivacore.com"],
        read=False,
    )
    return {"request": request}
