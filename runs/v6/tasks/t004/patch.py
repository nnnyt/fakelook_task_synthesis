"""World of t004: Product people who delete a channel message leave a first-level line about it;
in All Company a deleted message just disappears and its replies stay."""

GONE = "deletedDateTime"


def apply(w):
    def post(team, channel, text, sender, time, **kw):
        return w.teams.add_channel_message(team, channel, text, f"{sender}@cultivacore.com", time, **kw)

    def deleted(team, channel, text, sender, time, gone):
        # Posted first, so that the replies can be written; marked as deleted at the end of the history.
        m = post(team, channel, text, sender, time)
        taken_down.append((m, w.iso(gone)))
        return m

    taken_down = []

    # ---- 1. the history ------------------------------------------------------------------
    # Product / General: three messages that their senders deleted, each followed by a line of the sender.
    a = deleted("Product", "General", "roadmap review for Q4 is on Thursday 16 October, 14:00, room Cedar. please bring your top three bets.",
                "michelle.garcia", "2025-10-10 15:40", "2025-10-10 16:48")
    post("Product", "General", "works for me, i'll have the bets list ready by wednesday.", "oliver.baker", "2025-10-10 15:58", reply_to=a)
    post("Product", "General", "Withdrawn: my post with the Q4 roadmap review slot (Thursday 16 October). the room is double-booked, new slot follows.",
         "michelle.garcia", "2025-10-10 16:50")

    b = deleted("Product", "General", "beta signup numbers as of friday: 1,240 accounts, 31% activated. dashboard link: https://looker.cultivacore.com/dashboards/beta-signups",
                "lisa.lewis", "2025-10-10 19:20", "2025-10-11 08:47")
    post("Product", "General", "Withdrawn: the beta signup numbers from friday evening - the export counted test accounts twice.",
         "lisa.lewis", "2025-10-11 08:50")

    c = deleted("Product", "General", "decision from the pricing sync: the Starter tier stays at 12 seats, no change for the November launch.",
                "oliver.baker", "2025-10-13 09:05", "2025-10-13 10:17")
    post("Product", "General", "good, that keeps the comparison table simple.", "evelyn.bailey", "2025-10-13 09:31", reply_to=c)
    post("Product", "General", "Withdrawn: what i wrote this morning about the Starter tier seat limit.", "oliver.baker", "2025-10-13 10:20")

    # The other Product channels: the same.
    d = deleted("Product", "planning", "sprint 42 planning moves to Tuesday 14 October, 10:00.", "evelyn.bailey", "2025-10-10 11:05", "2025-10-10 12:28")
    post("Product", "planning", "Withdrawn: the new time for sprint 42 planning. it stays where it was in the calendar.", "evelyn.bailey", "2025-10-10 12:30")
    e = deleted("Product", "ship-it", "release 3.8 goes out Wednesday 15 October at 09:00, changelog: https://wiki.cultivacore.com/releases/3-8",
                "richard.bennett", "2025-10-11 09:15", "2025-10-13 08:02")
    post("Product", "ship-it", "ok, i'll line up the release notes for wednesday.", "gabriel.lopez", "2025-10-11 09:40", reply_to=e)
    post("Product", "ship-it", "Withdrawn: the release 3.8 date and changelog link from saturday, QA found a blocker. date to come.",
         "richard.bennett", "2025-10-13 08:05")

    # All Company / General: deleted messages of other teams' people; the replies stay and nothing else follows.
    f = deleted("All Company", "General", "all-hands moves to Thursday 16 October, 15:00, room Atlas.", "jessica.fernandez", "2025-10-07 10:05", "2025-10-07 11:30")
    post("All Company", "General", "thanks, moved it in my calendar.", "david.washington", "2025-10-07 10:21", reply_to=f)
    post("All Company", "General", "i can only see the replies here, the original post is gone. is thursday still right?", "susan.adams", "2025-10-07 13:42", reply_to=f)
    g = deleted("All Company", "General", "Q3 expense reports are due Friday 10 October, late ones go into the next cycle.", "matthew.taylor", "2025-09-30 09:12", "2025-09-30 16:03")
    post("All Company", "General", "noted, thanks.", "mary.williams", "2025-09-30 09:40", reply_to=g)
    post("All Company", "General", "was looking for the original post with the deadline and can't find it any more. does anyone still have the date?",
         "karen.robinson", "2025-10-01 08:26", reply_to=g)
    h = deleted("All Company", "General", "the workplace survey is open until Friday: https://forms.cultivacore.com/workplace-2025", "caleb.cooper", "2025-09-24 11:02", "2025-09-24 15:45")
    post("All Company", "General", "seems the original post with the survey link has disappeared. can somebody share the link again?",
         "donna.ford", "2025-09-25 09:03", reply_to=h)

    for m, gone in taken_down:
        w.update("channel_messages", "id = ?", (m,), **{GONE: gone})

    # ---- 2. what the request needs ---------------------------------------------------------
    # Deborah's message with the pilot start date (Friday), a colleague's answer to it, her other message
    # about the pilot (Monday), and Emily's mail that asks her to take the first one down.
    target = post("Product", "General", "onboarding pilot starts Monday 3 November. first cohort is 40 accounts, please plan support cover from that week on.",
                  "deborah.hamilton", "2025-10-10 17:25")
    reply = post("Product", "General", "great, i'll block that week for pilot support.", "gabriel.lopez", "2025-10-10 17:36", reply_to=target)
    other = post("Product", "General", "onboarding pilot: the kickoff deck is in the drive now. comments by Wednesday 15 October please, then it goes to the pilot accounts.",
                 "deborah.hamilton", "2025-10-13 08:15")
    mail = w.mail.add_mail(
        "Pilot start date in General",
        "Hi Deborah,\n\nthe pilot start date you posted in General on Friday does not hold: two of the pilot accounts came back today "
        "and cannot begin that week, and we have no new date yet. Could you take that message down, so that nobody plans around it?\n\n"
        "Thanks,\nEmily",
        "emily.bailey@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 16:34")
    return {"request": mail, "target": target, "reply": reply, "other": other}
