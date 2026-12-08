"""t047: the projector for the roadmap planning. All Company/General gets a history of question
threads that their askers closed; Deborah has an open question there about borrowing a projector,
and a mail from Operations offers two loaners, of which only one fits her session of 20 October."""

AC, PR, EN = "All Company", "Product", "Engineering"


def mail(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


def apply(w):
    def post(team, channel, who, time, text, **kw):
        return w.teams.add_channel_message(team, channel, text, mail(who), time, **kw)

    def settled(team, channel, who, time, text, edited):
        """The first post of a question thread, as it reads after its sender came back to it."""
        return post(team, channel, who, time, text, lastModifiedDateTime=w.iso(edited))

    # ---- 1. the history ---------------------------------------------------------------------
    g = (AC, "General")
    # Thursday 9 October
    r1 = settled(*g, "Ava Washington", "2025-10-09 08:40", "[RESOLVED] how do i get access to the shared finance folder "
                 "with the quarterly numbers? my request has been pending for a week now.", "2025-10-09 10:17")
    post(*g, "Mary Williams", "2025-10-09 09:02", "access requests for shared drives go through the IT portal now, not by mail. "
         "there's a 'shared drives' tile.", reply_to=r1)
    post(*g, "Ava Washington", "2025-10-09 10:15", "found the tile and it went through in minutes. all set, thanks mary!", reply_to=r1)
    w5a = post(*g, "Nancy Ali", "2025-10-09 16:20", "the wifi in meeting room 5A keeps dropping every few minutes, "
               "can someone have a look?")
    post(*g, "Owen Walker", "2025-10-09 16:45", "reset the access point in 5A, it should hold now.", reply_to=w5a)
    # Friday 10 October
    r2 = settled(*g, "Lucas Fernandez", "2025-10-10 14:30", "[RESOLVED] the coffee machine on the 2nd floor shows error E07 "
                 "since lunch. anyone know who looks after it?", "2025-10-13 08:52")
    post(*g, "Grace Watson", "2025-10-10 14:41", "that's the vendor, i'll put a ticket in with them.", reply_to=r2)
    post(*g, "Dorothy Bell", "2025-10-10 15:05", "the one on 3 works if you're desperate :)", reply_to=r2)
    # Monday 13 October
    post(*g, "Lucas Fernandez", "2025-10-13 08:50", "machine is running again this morning. thanks grace!", reply_to=r2)
    r3 = settled(*g, "Matthew Taylor", "2025-10-13 11:10", "[RESOLVED] can someone remind me where the 2026 holiday calendar "
                 "is posted? need it to plan time off for my team.", "2025-10-13 12:01")
    post(*g, "Olivia Anderson", "2025-10-13 11:25", "HR put it on the intranet under People > Time off.", reply_to=r3)
    post(*g, "Matthew Taylor", "2025-10-13 11:58", "got it there, that's what i needed. thanks olivia!", reply_to=r3)
    q4 = post(*g, "Thomas Mitchell", "2025-10-13 13:40", "is anyone else getting logged out of the expense tool every few "
              "minutes? lost my claim twice now.")
    post(*g, "Lily Lopez", "2025-10-13 13:52", "yes, same here since this morning.", reply_to=q4)

    # Product and Engineering (the latter a team the account cannot open) close their questions the same way.
    p = (PR, "General")
    r4 = settled(*p, "Michelle Garcia", "2025-10-13 15:05", "[RESOLVED] does anyone have the link to the new research "
                 "repository? the old bookmark goes to an empty page.", "2025-10-13 16:31")
    post(*p, "Lucas Wilson", "2025-10-13 15:20", "it moved with the drive migration, try the Research folder in the team drive.",
         reply_to=r4)
    post(*p, "Michelle Garcia", "2025-10-13 16:30", "there it is, thanks lucas!", reply_to=r4)

    eng = [r["email"] for r in w.q("select u.email from users u join team_members m on m.userId = u.id "
                                   "where m.teamId = 1 and u.email != 'system@cultivacore.com' order by u.id limit 2")]
    add = w.teams.add_channel_message
    e = add(EN, "General", "[RESOLVED] does the staging database still need a VPN connection? i can't reach it from the office.",
            eng[0], "2025-10-10 09:40", lastModifiedDateTime="2025-10-10T11:05:00Z")
    add(EN, "General", "yes, the office network was taken off the allow list last week.", eng[1], "2025-10-10 10:02", reply_to=e)
    add(EN, "General", "connected over the VPN and it works, thanks.", eng[0], "2025-10-10 11:03", reply_to=e)

    # ---- 2. what the request needs ----------------------------------------------------------
    question = post(*g, "Deborah Hamilton", "2025-10-10 11:05", "does anyone know where i can borrow a projector for monday "
                    "the 20th? we're doing our Q4 roadmap planning in a room without a screen, and the IT desk says all "
                    "of theirs are out until november.")
    post(*g, "Jack Washington", "2025-10-10 11:20", "IT told me the same last week, they're all at the training center.",
         reply_to=question)
    post(*g, "Susan Adams", "2025-10-10 11:48", "operations had a couple of loaners for the summer offsite. "
         "daniel hall might know where they are.", reply_to=question)
    request = w.mail.add_mail(
        "Projector for Monday",
        "Hi Deborah,\n\n"
        "Susan pointed me to your question in All Company General. Operations has two loaner projectors and I have "
        "put both on hold for Monday 20 October:\n\n"
        "- the Epson is free until 14:00, it goes to the finance training after that;\n"
        "- the BenQ is only free from 13:00, it is at the sales kickoff in the morning.\n\n"
        "Take the one that covers your roadmap planning session that afternoon. Just say in your thread in General "
        "which one you are taking, and I will release the other one from there. You can pick it up at the "
        "Operations desk on the 2nd floor.\n\n"
        "Cheers,\nDaniel",
        mail("Daniel Hall"), [w.me["email"]], sent="2025-10-13 15:40")
    return {"request": request, "question": question, "r1": r1, "r2": r2, "r3": r3, "r4": r4,
            "open": q4, "wifi": w5a}
