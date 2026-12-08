"""World of t010: what Product people write in the All Company channels, and Gabriel's request."""

TEAM = "All Company"


def apply(w):
    # 1. The history.
    # The first-level posts that Product people already wrote in All Company channels.
    product = [r["userId"] for r in w.q(
        "select tm.userId from team_members tm join teams t on t.id = tm.teamId "
        "where t.displayName = 'Product' and tm.email != 'system@cultivacore.com'")]
    company = w.one("select id from teams where displayName = ?", TEAM)["id"]
    marks = ",".join("?" * len(product))
    for m in w.q(f"select id, bodyContent from channel_messages where teamId = ? and replyToId is null "
                 f"and fromUserId in ({marks}) order by id", company, *product):
        w.update("channel_messages", "id = ?", (m["id"],), bodyContent="Product: " + m["bodyContent"])

    def post(channel, text, sender, time, reply_to=None):
        return w.teams.add_channel_message(TEAM, channel, text, f"{sender}@cultivacore.com", time, reply_to=reply_to)

    # Announcements: posts of Product people between the other departments' posts, and replies.
    a = post("Announcements", "Product: the admin portal beta opens to internal testers on monday. if you want an account, "
             "drop your name in the thread and we'll set you up before the weekend.", "madison.gomez", "2025-06-11 09:42")
    post("Announcements", "count me in, would love to poke around before customers do.", "ella.chen", "2025-06-11 10:05", reply_to=a)
    post("Announcements", "adding you now, ella. anyone else, same thread please.", "madison.gomez", "2025-06-11 10:31", reply_to=a)
    post("Announcements", "Product: quick ask for everybody who talks to customers. we are collecting the three most common "
         "onboarding complaints you hear, a one-liner each is plenty. send them to me by friday.", "deborah.hamilton", "2025-07-08 13:20")
    b = post("Announcements", "Product: release notes for the august update are in the drive now. short version: faster search, "
             "new export formats, and the old reports page is going away at the end of the month.", "lucas.wilson", "2025-08-06 15:03")
    post("Announcements", "finally, the export formats! thanks for the heads up.", "mary.williams", "2025-08-06 15:40", reply_to=b)
    post("Announcements", "Product: does anyone still use the legacy csv import? we would like to switch it off in october "
         "and need to know who that would hurt.", "emily.bailey", "2025-09-03 11:17")
    c = post("Announcements", "hey team, open enrollment starts on the 22nd. the plan overview is on the intranet, "
             "and we will run two q&a slots next week.", "mark.alexander", "2025-09-10 08:55")
    post("Announcements", "thanks mark, will the q&a slots be recorded?", "lisa.lewis", "2025-09-10 09:26", reply_to=c)
    post("Announcements", "Product: roadmap for q4 is final. the one-pager goes out by mail tomorrow, questions to your "
         "product contact as always.", "michelle.garcia", "2025-09-16 16:34")
    post("Announcements", "heads up, the badge readers on the second floor get replaced on thursday morning. "
         "expect the side entrance to be closed until about ten.", "owen.walker", "2025-09-23 12:08")
    post("Announcements", "Product: we are looking for five volunteers from other departments for a 20 minute click test "
         "of the new settings page next week. no preparation needed.", "oliver.baker", "2025-09-29 10:46")

    # 2. What the request needs.
    request = w.mail.add_mail(
        "Opening Friday's feedback session to the company",
        "Hi Deborah,\n\nas discussed this morning: could you put a note in the company's Announcements channel that "
        "anyone who wants to listen in on Friday's customer feedback session on Admin Portal usability is welcome?\n\n"
        "Please give them the start time (it is in your calendar, I don't have the invite) and say that whoever wants "
        "to join should let me know by Thursday, so that I can send them the dial-in.\n\nThanks,\nGabriel",
        "gabriel.lopez@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 16:10")
    return {"request": request}
