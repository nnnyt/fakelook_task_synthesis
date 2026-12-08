"""t015: the Admin Portal features go out on Thursday. Deborah's mailbox gets a history of
announcements of product releases to people across the company (her own and her colleagues'),
each with its note in All Company/Announcements, two announcements of Engineering's own platform
that have none, and Lisa Lewis's mail that asks her to send the next one."""

AC, CH = "All Company", "Announcements"


def mail(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


def apply(w):
    me = w.me["email"]
    ids = {}

    def announced(key, who, sent, to, subject, body, minutes, summary, cc=()):
        """A product release told to the company by mail, and the note that its sender left in the channel."""
        sender = mail(who)
        to = [mail(n) for n in to]
        ids[key] = w.mail.add_mail(subject, body + "\n\nAlso posted in #Announcements.", sender, to, sent=sent,
                                   cc=[mail(n) for n in cc], read=True)
        ids[key + "_note"] = w.teams.add_channel_message(AC, CH, f"By mail: {subject} - {summary}", sender,
                                                         w.shift(w.iso(sent), minutes=minutes))

    # ---- 1. the history ---------------------------------------------------------------------
    announced("p1", "Oliver Baker", "2025-08-07 14:10",
              ["Deborah Hamilton", "Elizabeth Foster", "Mason Hamilton", "Matthew Kelly", "Lisa White", "Owen Walker"],
              "QuickSync is live for all plans",
              "Hi all,\n\n"
              "this is the release announcement for QuickSync. Two-way sync has been switched on for every plan since 09:00 "
              "this morning. Customers do not have to set anything up: the connectors they already use keep working and "
              "pick up the new sync by themselves.\n\n"
              "For Sales: the feature is part of all plans, there is no add-on to sell. For Support: the help articles are "
              "updated, and the old 'manual refresh' button is gone from the toolbar, which will bring a few questions.\n\n"
              "Best,\nOliver",
              6, "two-way sync is on for every plan since this morning, nothing to set up on the customer side.")
    announced("p2", "Deborah Hamilton", "2025-08-21 10:32",
              ["Stephanie Wilson", "Daniel Anderson", "Jacob Levy", "Penelope Alexander", "Grace Watson", "Emily Bailey"],
              "SmartTime rolls out to all workspaces today",
              "Hello everyone,\n\n"
              "a short release announcement from the Product side: SmartTime rolls out to all workspaces today, in three "
              "waves between 12:00 and 16:00 UTC. It suggests meeting slots from the working hours that people have set, "
              "and it is on by default; an admin can switch it off for a workspace under Settings > Scheduling.\n\n"
              "Nothing changes for workspaces that were in the beta. The one-page summary for customer calls is attached "
              "to the launch page on the intranet.\n\n"
              "Thanks to everybody who tested it over the summer.\n\nDeborah",
              4, "slot suggestions from working hours, on by default, rollout in three waves until 16:00 UTC.",
              cc=["Lucas Wilson"])
    announced("p3", "Emily Bailey", "2025-09-04 16:05",
              ["Deborah Hamilton", "Mary Williams", "Lucas Fernandez", "Thomas Mitchell", "Daniel Hall"],
              "Notification Service: quiet hours and the daily digest have shipped",
              "Hi all, the release announcement in two lines: quiet hours and the daily digest shipped at 15:30 today for "
              "everyone on the Notification Service. Both are off until a user turns them on.\n\nEmily",
              3, "both shipped at 15:30 for everyone on the service and stay off until a user turns them on.")
    announced("p4", "Richard Bennett", "2025-09-18 09:20",
              ["Deborah Hamilton", "Luke Thompson", "Ethan Coleman", "Matthew Kelly", "Joseph Moore", "Logan Foster", "George Nelson"],
              "File Management update goes out tonight",
              "Good morning,\n\n"
              "here is the release announcement for the File Management update, which goes out tonight between 22:00 and "
              "23:00 UTC. It brings shared folders with their own permissions, version history for every file (30 days), "
              "and a larger upload limit of 2 GB.\n\n"
              "Finance asked about storage: version history does not count against a customer's quota this year. "
              "We will look at it again with the January numbers.\n\n"
              "During the hour of the rollout uploads may be slow; nothing is taken offline.\n\n"
              "Regards,\nRichard",
              9, "shared folders, 30 days of version history and a 2 GB upload limit, tonight between 22:00 and 23:00 UTC.")
    announced("p5", "Deborah Hamilton", "2025-09-29 11:48",
              ["Elizabeth Foster", "Cameron Bryant", "Lucas Fernandez", "Aria Cooper", "Ethan Murphy", "Oliver Baker", "Mark Clark"],
              "Developer API: webhooks and higher rate limits from Wednesday",
              "Hi all,\n\n"
              "release announcement for the Developer API: from Wednesday 1 October customers can subscribe to webhooks for "
              "the six most used events, and the rate limit goes from 60 to 300 calls a minute on the paid plans.\n\n"
              "The free plan keeps its limit. The docs go live at the same time; partners who asked for early access have "
              "had them since last week and found nothing that blocks them.\n\n"
              "If a customer asks for an event that is not on the list, send it my way, we are collecting them for the "
              "next round.\n\nDeborah",
              5, "webhooks for the six most used events and 300 calls a minute on paid plans, from Wednesday 1 October.")
    announced("p6", "Caleb Cooper", "2025-10-08 13:15",
              ["Deborah Hamilton", "Mason Hamilton", "Stephanie Wilson", "Jacob Levy", "David Washington", "Lisa Lewis"],
              "New pricing page and in-app upgrade flow are live",
              "Hi all, release announcement in short: the new pricing page and the in-app upgrade flow went live at noon. "
              "The sales decks already show the new plan names.\n\nCaleb",
              7, "both went live at noon, and the sales decks already show the new plan names.")

    # Engineering tells its own people about its own platform by mail and leaves it at that.
    ids["e1"] = w.mail.add_mail(
        "Release announcement: build platform 4.2 with faster CI runners",
        "Hi all,\n\n"
        "build platform 4.2 is out since this morning. The CI runners moved to the new machine type, which cut the "
        "median pipeline from 14 to 9 minutes in our tests. The cache format changed, so the first run of every "
        "repository will be slow once.\n\n"
        "Nothing to do for the product managers on this list, except to expect slightly earlier demo builds.\n\n"
        "Donna",
        mail("Donna Ford"), [mail(n) for n in ("Lucas Ward", "Cameron Wang", "Richard Foster", "Mary Ford", "Deborah Hamilton",
                                               "Michelle Garcia")], sent="2025-09-11 15:40", read=True)
    ids["e2"] = w.mail.add_mail(
        "Release announcement: data platform moves to the new staging cluster",
        "Hello,\n\n"
        "the data platform runs on the new staging cluster from today. Connection strings stay the same; the old "
        "cluster is read-only until Friday 10 October and is switched off after that. If a job of yours still writes "
        "to it, it will fail loudly, not silently.\n\n"
        "Amelia",
        mail("Amelia Hill"), [mail(n) for n in ("Michelle Coleman", "Isaac Watson", "Ava Washington", "Andrew Torres",
                                                "Deborah Hamilton", "Richard Bennett")], sent="2025-10-03 10:05", read=True)

    # ---- 2. what the request needs ----------------------------------------------------------
    ids["request"] = w.mail.add_mail(
        "Admin Portal: what goes out on Thursday",
        "Hi Deborah,\n\n"
        "engineering signed off this afternoon, so the Admin Portal features go out on Thursday 16 October as planned. "
        "I am at the customer workshop until Friday and will not get to it: could you send the announcement for me "
        "tomorrow?\n\n"
        "What is in:\n"
        "- the redesigned navigation (new sidebar, and a search over all settings)\n"
        "- bulk user import from a CSV file\n"
        "- audit log export through the API\n\n"
        "What is not in: SSO group mapping. It slipped to November, so please do not promise it for Thursday.\n\n"
        "The rollout starts at 08:00 UTC and should have reached every workspace by noon. No downtime.\n\n"
        "Thank you!\nLisa",
        mail("Lisa Lewis"), [me], sent="2025-10-13 15:20")
    return ids
