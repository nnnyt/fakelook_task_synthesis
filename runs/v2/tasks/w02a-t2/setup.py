def apply(w):
    mail_id = w.add_mail(
        "oliver.baker@cultivacore.com",
        "Demo day prep - can you send the team a note?",
        "Hi Deborah,\n\n"
        "Could you send the Product team a reminder about demo day prep this time? "
        "Here is what it should say:\n\n"
        "\"Demo day is next Thursday. Please upload your demo slides to the shared drive "
        "and book your rehearsal slot with Oliver by Friday.\"\n\n"
        "Please send it to Richard Bennett, Emily Bailey, Lisa Lewis, "
        "Michelle Garcia and me.\n\n"
        "Thanks,\nOliver",
        "2025-10-13 15:20",
        to=["deborah.hamilton@cultivacore.com"],
    )
    return {"request": mail_id}
