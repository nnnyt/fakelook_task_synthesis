"""World of t018: the channels of the Product team space and of All Company, and Madison's request."""


def apply(w):
    # 1. The history.
    # The topic channels that the Product team has had since March.
    product = w.one("select id from teams where displayName = 'Product'")["id"]
    company = w.one("select id from teams where displayName = 'All Company'")["id"]
    for name, text in (
        ("planning", "Contact: Lucas Wilson - quarterly and sprint planning, priorities and trade-offs"),
        ("projects", "Contact: Michelle Garcia - status of the running projects and questions about them"),
        ("ship-it", "Contact: Oliver Baker - release dates, launch checklists and what went out"),
    ):
        w.update("channels", "teamId = ? and displayName = ?", (product, name), description=text)

    # Three channels that Product people opened later, each with its first messages.
    def post(channel, text, sender, time, reply_to=None):
        return w.teams.add_channel_message("Product", channel, text, f"{sender}@cultivacore.com", time, reply_to=reply_to)

    w.teams.add_channel("Product", "customer-feedback",
                        "Contact: Emily Bailey - what we hear in customer calls and support tickets, sorted by product area",
                        creator="emily.bailey@cultivacore.com", created="2025-05-06 09:12")
    a = post("customer-feedback", "opened this one so the call notes stop getting lost in General. one thread per product "
             "area please, i'll start with onboarding.", "emily.bailey", "2025-05-06 09:20")
    post("customer-feedback", "nice. i have two tickets about the csv export from last week, adding them under reporting.",
         "lisa.lewis", "2025-05-06 11:47", reply_to=a)
    post("customer-feedback", "three calls this week mentioned the new filter bar, all positive. details in the thread "
         "on search.", "evelyn.bailey", "2025-09-18 14:02")

    w.teams.add_channel("Product", "pricing-experiments",
                        "Contact: Richard Bennett - set-up and results of the tests on the pricing page",
                        creator="richard.bennett@cultivacore.com", created="2025-07-22 13:40")
    b = post("pricing-experiments", "new channel for the pricing page tests. first one (annual toggle on by default) "
             "starts on monday, i will post the numbers here every friday.", "richard.bennett", "2025-07-22 13:52")
    post("pricing-experiments", "can you add the trial-to-paid rate to the friday numbers? finance keeps asking.",
         "michelle.garcia", "2025-07-23 08:31", reply_to=b)
    post("pricing-experiments", "week 6: the annual toggle variant is still ahead, but the gap is closing. "
         "table is in the drive.", "richard.bennett", "2025-09-05 15:16")

    w.teams.add_channel("Product", "competitor-watch",
                        "Contact: Deborah Hamilton - what competitors ship and announce, and what it means for our roadmap",
                        creator="deborah.hamilton@cultivacore.com", created="2025-09-02 10:05")
    c = post("competitor-watch", "i set this up after last week's roadmap review: if you see a competitor launch, "
             "a pricing change or a job ad that tells us something, drop it here with a link.", "deborah.hamilton",
             "2025-09-02 10:11")
    post("competitor-watch", "will do. first one: two of them announced an ai summary feature this month.",
         "gabriel.lopez", "2025-09-02 16:28", reply_to=c)
    post("competitor-watch", "saw a webinar invite for a new admin console from the usual suspect, link in the thread.",
         "oliver.baker", "2025-10-02 09:44")

    # The channels of the whole company, written the ordinary way.
    for name, text in (
        ("Announcements", "Company-wide news from leadership and the departments. Please keep replies short."),
        ("wins", "Share customer wins, shipped work and anything worth celebrating"),
        ("random", "Off-topic: lunch plans, pet pictures, things you found on the internet"),
    ):
        w.update("channels", "teamId = ? and displayName = ?", (company, name), description=text)

    # 2. What the request needs.
    request = w.mail.add_mail(
        "Channel for the churn interviews",
        "Hi Deborah,\n\nthe churn interviews you are running start on Monday (20 October), and Evelyn and I already have "
        "the first four calls booked. Before the notes end up all over General again: could you open a channel for "
        "them in our team space? You own the space, so I would rather not open one myself.\n\n"
        "Name: churn-interviews\n"
        "It is meant for the notes of every interview with a customer who cancelled, and for the patterns we see "
        "across them.\n\n"
        "And please drop a line in General once it is there, so that everybody knows where the notes go from now on.\n\n"
        "Thanks,\nMadison",
        "madison.gomez@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 15:26")
    return {"request": request}
