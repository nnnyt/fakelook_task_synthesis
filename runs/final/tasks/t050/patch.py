"""World of t050: how every department writes its own posts in the All Company channels, and Mary's request."""

TEAM = "All Company"

# First-level All Company posts of people who belong to no department team go to a colleague of the
# same department (the CEO's to an Operations colleague), so that every such post has a writer's team.
REASSIGN = {
    "daniel.anderson@cultivacore.com": "mason.hamilton@cultivacore.com",
    "susan.adams@cultivacore.com": "isaac.watson@cultivacore.com",
    "lucas.fernandez@cultivacore.com": "jacob.levy@cultivacore.com",
    "ethan.bryant@cultivacore.com": "gabriel.lopez@cultivacore.com",
    "cameron.washington@cultivacore.com": "jack.washington@cultivacore.com",
}


def apply(w):
    company = w.one("select id from teams where displayName = ?", TEAM)["id"]

    # 1. The history.
    # Every first-level post of a person in the All Company channels begins with the writer's team.
    for old, new in REASSIGN.items():
        u = w.one("select id, displayName, email from users where email = ?", new)
        o = w.one("select id from users where email = ?", old)
        w.run("update channel_messages set fromUserId = ?, fromDisplayName = ?, fromEmail = ? "
              "where teamId = ? and replyToId is null and fromUserId = ?",
              u["id"], u["displayName"], u["email"], company, o["id"])
    team_of = {r["userId"]: r["team"] for r in w.q(
        "select tm.userId, t.displayName team from team_members tm join teams t on t.id = tm.teamId "
        "where t.id != ? and tm.email != 'system@cultivacore.com'", company)}
    for m in w.q("select id, fromUserId, bodyContent from channel_messages where teamId = ? and replyToId is null "
                 "and fromEmail != 'system@cultivacore.com' order by id", company):
        w.update("channel_messages", "id = ?", (m["id"],), bodyContent=team_of[m["fromUserId"]] + ": " + m["bodyContent"])

    # New first-level posts of Product people in All Company / General, between the other departments' posts,
    # and two replies without a mark.
    def post(text, sender, time, reply_to=None):
        return w.teams.add_channel_message(TEAM, "General", text, f"{sender}@cultivacore.com", time, reply_to=reply_to)

    a = post("Product: we are moving the quarterly customer advisory board to the big room on the 4th floor. "
             "if you booked it for the morning of the 9th, could you ping me so we can swap?", "michelle.garcia", "2025-09-29 10:12")
    post("that's mine, happy to swap, i only need a small room anyway.", "grace.allen", "2025-09-29 10:40", reply_to=a)
    b = post("Product: we would love five people from outside product for a 30 minute interview about how you "
             "use the dashboards day to day. no prep, coffee is on us. reply here if you're in.", "deborah.hamilton", "2025-10-02 09:05")
    post("count me in, thursday afternoons work best for me.", "matthew.kelly", "2025-10-02 09:31", reply_to=b)
    post("Product: lost and found: someone left a grey laptop charger in the focus room next to the kitchen "
         "after yesterday's demo. it's on my desk until someone claims it.", "oliver.baker", "2025-10-07 16:22")

    # 2. What the request needs: Mary's mail. The facts (what sets the bug off, who owns it) are in the
    # PMGT-235 thread of the base data (mails 4372-4376).
    request = w.mail.add_mail(
        "tasks showing up twice in the PMGT dashboard",
        "Hi Deborah,\n\ntwo of my reps found every task they touched this afternoon twice in the PMGT dashboard, "
        "and both opened a support ticket. Support says it's a known one on your side, PMGT-235.\n\n"
        "Could you put a short heads-up in the company General channel so the whole company knows what is going on? "
        "Mostly what sets it off, so people can steer clear of it, and who they should send cases to instead of "
        "opening more tickets.\n\nThanks!\nMary",
        "mary.williams@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 19:24")
    return {"request": request}
