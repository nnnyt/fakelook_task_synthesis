def apply(w):
    w.add_mail(
        "richard.foster@cultivacore.com",
        "Engineering weekly update - can you send it this week?",
        "Hi Deborah,\n\nI am out until Thursday and the weekly update for Engineering still has to go out. "
        "Could you send it this week, to Mary Ford, Isaac Watson and Lily Lopez (mary.ford@cultivacore.com, "
        "isaac.watson@cultivacore.com, lily.lopez@cultivacore.com)?\n\n"
        "Subject: Engineering weekly update\n\n"
        "Text:\n"
        "Hi all,\n"
        "The payments service migration reached 80 percent this week.\n"
        "Two flaky test suites were fixed; open incidents are down to one.\n"
        "Release 4.3 is planned for 24 October.\n"
        "More detail in the team channel.\n"
        "Thanks\n\n"
        "Thanks a lot,\nRichard",
        "2025-10-13 15:20",
        to=["deborah.hamilton@cultivacore.com"],
        read=False,
    )
