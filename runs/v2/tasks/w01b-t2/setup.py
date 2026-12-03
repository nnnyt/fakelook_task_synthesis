def apply(w):
    mail_id = w.add_mail(
        "jackson.carter@cultivacore.com",
        "Engineering update for this week",
        "Hi Deborah,\n\nCould you send this week's Engineering update to the whole Engineering team? "
        "The subject is \"[ENG] Weekly update\". Here is the text:\n\n"
        "Hi all,\nThis week: the release branch is cut on Wednesday, the performance review is on Thursday, "
        "and the staging freeze starts on Friday.\nRegards\n\nThanks,\nJackson",
        "2025-10-13 16:20",
        to=["deborah.hamilton@cultivacore.com"],
        folder="Inbox",
        read=False,
    )
    return {"request": mail_id}
