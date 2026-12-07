"""World of t002: Deborah's mail with outside people and her sign-off requests.

Three regularities, none stated anywhere:
- a reply to a person outside the company carries the replier's team record keeper as a hidden recipient
  (Product: Madison Gomez; Marketing: Dorothy Bryant; Sales: Ethan Coleman; ...); replies to colleagues carry nobody;
- a colleague's sign-off request that Deborah has answered has its flag set to complete;
- a handled mail of an outside person lies in Deborah's folder of the month in which it was received.
"""
import json

ME = "deborah.hamilton@cultivacore.com"
KEEPER = "madison.gomez@cultivacore.com"            # Product
TEAM_KEEPERS = {2: KEEPER, 4: "dorothy.bryant@cultivacore.com", 3: "ethan.coleman@cultivacore.com",
                5: "jack.washington@cultivacore.com", 6: "caleb.murphy@cultivacore.com",
                7: "david.washington@cultivacore.com", 8: "jacob.levy@cultivacore.com"}
AUTOMATED = ("newsletter", "notifications", "updates", "noreply", "no-reply", "system", "alerts")

WILLIAM = "william.wilson311@slack.com"             # Digital Marketing Agency
CALEB = "caleb.cooper@cultivacore.com"              # Marketing Manager


def outside_person(address):
    address = (address or "").lower()
    return "@" in address and not address.endswith("@cultivacore.com") and address.split("@")[0] not in AUTOMATED


def keeper_of(w, user_id):
    """The record keeper of a user's team (not of 'All Company'), or None."""
    for r in w.q("select tm.teamId from team_members tm join teams t on t.id = tm.teamId where tm.userId = ? and t.displayName <> 'All Company' order by tm.teamId", user_id):
        if r["teamId"] in TEAM_KEEPERS:
            return TEAM_KEEPERS[r["teamId"]]
        low = w.q("select u.email from team_members tm join users u on u.id = tm.userId where tm.teamId = ? and u.email not like 'system@%' order by u.id limit 1", r["teamId"])
        if low:
            return low[0]["email"]
    return None


def restate_base(w):
    """The base data, made consistent with the three regularities."""
    # Mails that somebody of the company wrote back to an outside person who had written before in the
    # same conversation: the keeper of the writer's team is added as a hidden recipient.
    outside = [m for m in w.q("select id, conversationId, sender_address, receivedDateTime from messages where sender_address not like '%@cultivacore.com'") if outside_person(m["sender_address"])]
    firsts = {}
    for m in outside:
        key = (m["conversationId"], m["sender_address"].lower())
        if m["receivedDateTime"] and (key not in firsts or m["receivedDateTime"] < firsts[key]):
            firsts[key] = m["receivedDateTime"]
    conversations = sorted({c for c, _ in firsts})
    n = 0
    for conv in conversations:
        for m in w.q("select m.id, m.sender_address, m.sentDateTime, m.toRecipients, u.id as uid from messages m join users u on lower(u.email) = lower(m.sender_address) "
                     "where m.conversationId = ? and m.sender_address like '%@cultivacore.com' and m.sentDateTime is not null", conv):
            to = (m["toRecipients"] or "").lower()
            answered = [a for (c, a), t in firsts.items() if c == conv and a in to and t < m["sentDateTime"]]
            keeper = keeper_of(w, m["uid"])
            if not answered or not keeper or keeper.lower() == m["sender_address"].lower() or keeper.lower() in to:
                continue
            name = w.one("select displayName from users where email = ?", keeper)["displayName"]
            w.db.execute("update messages set bccRecipients = ? where id = ?", (json.dumps([{"emailAddress": {"name": name, "address": keeper}}]), m["id"]))
            n += 1
    w.log.append(f"base replies to outside people restated with the team's keeper: {n}")

    # The one approval request of the base data that Deborah answered (Lucas Ward, 8 September).
    w.update("messages", "id = 988 and subject = 'Approval Needed for Project X'", flagStatus="complete")


def apply(w):
    inbox = w.one("select id from folders where userId = ? and displayName = 'Inbox'", w.me["id"])["id"]

    # ------------------------------------------------------------------ 1. the history
    restate_base(w)

    # Month folders. The outside people's mails of the base data (interview candidates) go into them.
    old = [m for m in w.q("select m.id, m.sender_address, substr(m.receivedDateTime, 1, 7) as month from messages m join email_folders ef on ef.emailId = m.id "
                          "where ef.userId = ? and ef.folderId = ? and m.sender_address not like '%@cultivacore.com' and m.receivedDateTime < '2025-10-14'", w.me["id"], inbox)
           if outside_person(m["sender_address"])]
    for month in sorted({m["month"] for m in old} | {"2025-08", "2025-09", "2025-10"}):
        w.mail.add_folder(month)
    for m in old:
        folder = w.one("select id from folders where userId = ? and displayName = ?", w.me["id"], m["month"])["id"]
        w.update("email_folders", "userId = ? and emailId = ? and folderId = ?", (w.me["id"], m["id"], inbox), folderId=folder, isRead=1)

    def exchange(sender, received, subject, body, answered, answer, thread=None):
        """A mail of an outside person to Deborah, filed, and her reply to it. Returns (mail, reply)."""
        mail = w.mail.add_mail(subject, body, sender, ME, sent=received, folder=received[:7], reply_to=thread)
        reply = w.mail.add_mail(subject if subject.startswith("Re: ") else "Re: " + subject, answer, ME, sender, sent=answered, bcc=[KEEPER], reply_to=mail)
        return mail, reply

    exchange("jane.williams@adobe.com", "2025-08-20 10:12", "Pricing benchmark study - draft findings",
             "Hi Deborah,\n\nThe draft of the pricing benchmark is ready. Before I finalise it: do you want the mid-market tier split into two bands, as we discussed on the call, or kept as one?\n\nBest regards,\nJane Williams\nStrategic Consulting Group",
             "2025-08-21 08:47", "Hi Jane,\n\nPlease split it into two bands; the lower one is where we see most of the churn. The rest of the outline looks right to me.\n\nThanks,\nDeborah")
    exchange("john.thomas@atlassian.com", "2025-08-28 15:31", "Icon set for the new navigation - delivery",
             "Hello Deborah,\n\nAttached to our shared space you will find the 42 icons in SVG and PNG. Two of them (export, bulk edit) come in two variants; tell me which you prefer and I will remove the others.\n\nKind regards,\nJohn Thomas\nCreative Design Studio",
             "2025-09-01 09:20", "Hello John,\n\nThank you, they look great. For both icons we take the outlined variant.\n\nBest,\nDeborah")
    exchange("sarah.smith@salesforce.com", "2025-09-09 13:05", "Hosting quote for the analytics sandbox",
             "Hi Deborah,\n\nAs requested, the quote for the sandbox: 3 nodes, 12 months, USD 1,150 per month, with a 30-day exit clause. It is valid until the end of the month.\n\nRegards,\nSarah Smith\nCloud Services Inc",
             "2025-09-10 10:02", "Hi Sarah,\n\nThanks for the quick turnaround. Could you also price the same setup for 6 months? We may not need it beyond the pilot.\n\nBest,\nDeborah")
    w1, past1 = exchange(WILLIAM, "2025-09-17 09:26", "Launch video for the Q4 release - first questions",
                     "Hi Deborah,\n\nCaleb Cooper asked us to produce the video for your Q4 release and said you own the product side. Two questions to start with: which three features should the video show, and is there a customer we may quote?\n\nBest,\nWilliam Wilson\nDigital Marketing Agency",
                     "2025-09-18 08:55", "Hi William,\n\nGood to meet you. The three features: the recommendation engine, the guided navigation and the new notification settings. For the quote I will ask one of our pilot customers and come back to you.\n\nBest,\nDeborah")
    w2, past2 = exchange(WILLIAM, "2025-09-22 14:18", "Re: Launch video for the Q4 release - first questions",
                     "Hi Deborah,\n\nThanks. For the screen recordings we need a demo account with sample data. Can your team provide one, or should we record from screenshots?\n\nBest,\nWilliam",
                     "2025-09-23 11:40", "Hi William,\n\nA demo account is better. I will have one set up with the retail sample data; you will get the login from our IT desk this week.\n\nBest,\nDeborah", thread=w1)
    _, past3 = exchange(WILLIAM, "2025-09-24 16:02", "Re: Launch video for the Q4 release - first questions",
             "Hi Deborah,\n\nThe login works, thank you. One last point before I write the brief: is the release date of 18 November fixed? The delivery plan depends on it.\n\nBest,\nWilliam",
             "2025-09-25 09:14", "Hi William,\n\nYes, 18 November is fixed. Please plan the delivery of the final cut for the week before.\n\nBest,\nDeborah", thread=w2)
    exchange("david.rodriguez869@salesforce.com", "2025-09-29 11:48", "Pilot feedback from our plant managers",
             "Dear Deborah,\n\nOur four plant managers have used the dashboard for three weeks now. The summary: they like the alerts, they miss an export to Excel. Shall I send you the full notes?\n\nKind regards,\nDavid Rodriguez\nManufacturing Partners",
             "2025-10-01 08:33", "Dear David,\n\nYes please, the full notes would help a lot. The export is planned for the next release; I can show you a preview when we speak.\n\nBest regards,\nDeborah")
    exchange("jane.hernandez@oracle.com", "2025-10-02 10:07", "Reference call for the recommendation engine",
             "Hi Deborah,\n\nYou asked whether we would speak to one of your prospects as a reference. We are happy to; our head of merchandising could do a 30-minute call in the second half of the month.\n\nBest,\nJane Hernandez\nBusiness Partners Ltd",
             "2025-10-03 15:21", "Hi Jane,\n\nThat is very kind, thank you. I will check with the prospect and send you two or three dates.\n\nBest,\nDeborah")
    exchange("john.garcia@accounting.com", "2025-10-08 09:52", "Acme renewal - roadmap questions",
             "Hello Deborah,\n\nBefore we renew, our team would like to know two things: when does single sign-on arrive, and will the audit log be part of the standard plan?\n\nRegards,\nJohn Garcia\nAcme Corp",
             "2025-10-09 13:44", "Hello John,\n\nSingle sign-on is planned for the first quarter. The audit log stays in the enterprise plan, with a 90-day history in the standard plan.\n\nBest regards,\nDeborah")
    exchange("michael.garcia@atlassian.com", "2025-10-13 12:48", "Beta access for two more stores",
             "Hi Deborah,\n\nThe beta goes well in our three stores. Could we add the two stores in the north region as well? They have about 40 users together.\n\nThanks,\nMichael Garcia\nRetail Solutions Inc",
             "2025-10-13 13:12", "Hi Michael,\n\nGlad to hear it. Yes, we can add both stores; please send me the store ids and I will have them enabled.\n\nBest,\nDeborah")

    # The same in two other teams: an outside person wrote to a colleague and to Deborah, and the colleague answered.
    m = w.mail.add_mail("Joint webinar in November - speakers",
                        "Hi Caleb, hi Deborah,\n\nFor the joint webinar we need one speaker from each side by the end of next week. On ours it will be our head of retail. Who will it be on yours?\n\nBest,\nSarah Brown\nBusiness Partners Ltd",
                        "sarah.brown@dropbox.com", [CALEB, ME], sent="2025-09-15 10:40", folder="2025-09")
    w.mail.add_mail("Re: Joint webinar in November - speakers",
                    "Hi Sarah,\n\nDeborah and I spoke this morning: Emily Bailey from Product will present our part. I will send you her short bio.\n\nBest,\nCaleb",
                    CALEB, ["sarah.brown@dropbox.com", ME], sent="2025-09-15 15:05", bcc=[TEAM_KEEPERS[4]], reply_to=m, read=True)
    m = w.mail.add_mail("Demo for our operations team",
                        "Hello Stephanie, hello Deborah,\n\nOur operations team would like to see the scheduling module live. Would a one-hour demo in the last week of October be possible?\n\nKind regards,\nJane Miller\nStrategic Consulting Group",
                        "jane.miller358@amazon.com", ["stephanie.wilson@cultivacore.com", ME], sent="2025-10-07 11:22", folder="2025-10")
    w.mail.add_mail("Re: Demo for our operations team",
                    "Hello Jane,\n\nWith pleasure. I will send you three possible dates tomorrow; Deborah will join for the product questions.\n\nKind regards,\nStephanie",
                    "stephanie.wilson@cultivacore.com", ["jane.miller358@amazon.com", ME], sent="2025-10-07 16:48", bcc=[TEAM_KEEPERS[3]], reply_to=m, read=True)

    # Colleagues' sign-off requests that Deborah answered.
    def signoff(sender, received, subject, body, answered, answer):
        mail = w.mail.add_mail(subject, body, sender, ME, sent=received, read=True, flagStatus="complete")
        w.mail.add_mail("Re: " + subject, answer, ME, sender, sent=answered, reply_to=mail)
        return mail

    signoff("richard.bennett@cultivacore.com", "2025-08-18 11:03", "PRD for bulk export: your sign-off before Thursday?",
            "Hi Deborah,\n\nThe PRD for bulk export is in the Product drive. Could you review sections 3 and 4 and approve it? Engineering wants to start estimating on Thursday.\n\nThanks,\nRichard",
            "2025-08-19 09:30", "Hi Richard,\n\nRead it. Approved, with one change: please move the CSV size limit from section 4 to the open questions.\n\nDeborah")
    signoff("william.fernandez@cultivacore.com", "2025-08-26 09:40", "Q4 tooling budget for Product - sign-off needed",
            "Deborah,\n\nAttached view of the Q4 tooling budget for Product: USD 18,200, of which 6,000 for the research panel. I need your approval before I send it to George.\n\nWilliam",
            "2025-08-26 14:15", "William,\n\nThe numbers are right. You have my approval.\n\nDeborah")
    signoff("michelle.garcia@cultivacore.com", "2025-09-04 10:21", "Release notes for the autocomplete update: sign-off please",
            "Hi Deborah,\n\nCould you review the release notes for the autocomplete update? They go out on Monday and I would like your approval on the wording of the known issues.\n\nMichelle",
            "2025-09-04 16:37", "Hi Michelle,\n\nApproved. I would only shorten the second known issue to one sentence.\n\nDeborah")
    signoff(CALEB, "2025-09-12 13:15", "Sign-off needed: landing page copy for the September webinar",
            "Hi Deborah,\n\nThe copy for the webinar landing page is in the Marketing drive. Could you review the product claims in the second paragraph and approve them?\n\nThanks,\nCaleb",
            "2025-09-12 17:02", "Hi Caleb,\n\nThe claims are fine, approved. Please write 'up to 30%' and not '30%' in the headline.\n\nDeborah")
    signoff("logan.foster@cultivacore.com", "2025-09-19 15:44", "Support rota change during launch week - your sign-off",
            "Hi Deborah,\n\nFor launch week I would move two people from the back office to first-line support. As the product owner you have to approve the plan; it is one page, in the Operations drive.\n\nLogan",
            "2025-09-22 09:08", "Hi Logan,\n\nI reviewed the plan this morning. Approved as it is.\n\nDeborah")
    signoff("stephanie.wilson@cultivacore.com", "2025-09-30 12:26", "Sign-off on the pricing one-pager for Acme",
            "Hi Deborah,\n\nBefore I send the pricing one-pager to Acme: could you review the feature list per plan and approve it? I do not want to promise anything that is not on the roadmap.\n\nStephanie",
            "2025-10-01 10:51", "Hi Stephanie,\n\nNot yet: the audit log is listed in the standard plan, and it belongs to the enterprise plan. With that corrected you have my approval.\n\nDeborah")
    signoff("lucas.wilson@cultivacore.com", "2025-10-07 08:58", "Roadmap slide for the board pack - need your sign-off",
            "Deborah,\n\nI have put your part of the roadmap on one slide for the board pack. Please review it and approve it today if you can.\n\nLucas",
            "2025-10-07 12:40", "Lucas,\n\nApproved. The dates are the ones we agreed.\n\nDeborah")
    signoff("olivia.anderson@cultivacore.com", "2025-10-09 14:09", "Interview panel for the Associate PM role: sign-off?",
            "Hi Deborah,\n\nFor the Associate PM role I propose a panel of Gabriel Lopez, Emily Bailey and you. Could you approve the panel so that I can send the invitations?\n\nOlivia",
            "2025-10-10 09:17", "Hi Olivia,\n\nThe panel is fine with me, approved.\n\nDeborah")
    signoff("emily.bailey@cultivacore.com", "2025-10-13 13:41", "Sign-off needed: A/B test plan for the onboarding checklist",
            "Hi Deborah,\n\nThe test plan for the onboarding checklist is ready: two variants, two weeks, success metric is day-7 activation. Could you review and approve it, so that we can start on Wednesday?\n\nEmily",
            "2025-10-13 14:22", "Hi Emily,\n\nReviewed and approved. Please add the sample size per variant to the plan.\n\nDeborah")
    signoff("david.washington@cultivacore.com", "2025-10-13 16:12", "Sign-off please - invoice for the user research incentives",
            "Hi Deborah,\n\nThe invoice for the user research incentives of September has arrived: USD 2,340 for 26 participants. It needs your approval before I can pay it.\n\nDavid",
            "2025-10-13 16:48", "Hi David,\n\n26 participants is correct. Approved.\n\nDeborah")
    signoff("aria.lee@cultivacore.com", "2025-10-13 18:33", "Messaging for RevUp: your sign-off on the final wording",
            "Hi Deborah,\n\nThis is the final wording of the three key messages for RevUp. Could you review them once more and approve them? The agency starts with the layouts tomorrow.\n\nAria",
            "2025-10-13 19:05", "Hi Aria,\n\nAll three are approved. Thank you for taking up my comments on the second one.\n\nDeborah")

    # ------------------------------------------------------------------ 2. what the request needs
    brief = w.mail.add_mail("Launch video brief - two options and kickoff",
                            "Hi Deborah,\n\nHere is the brief for the launch video, in two options:\n\n"
                            "Option A: a 60-second teaser, screen recordings only, two production days, USD 9,400.\n"
                            "Option B: a 90-second walkthrough with a customer quote, three production days, USD 13,800.\n\n"
                            "Both can be delivered in the week before 18 November if we start this month. For the 45-minute kickoff call I can offer two slots: "
                            "Tuesday 21 October at 10:30 UTC or Thursday 23 October at 14:00 UTC. Tell me which option and which slot you take, and I will send the invitation.\n\n"
                            "Best,\nWilliam Wilson\nDigital Marketing Agency",
                            WILLIAM, ME, sent="2025-09-30 16:10", read=True)
    request = w.mail.add_mail("Launch video brief - your sign-off?",
                              "Hi Deborah,\n\nWilliam Wilson of Digital Marketing Agency sent you the brief for the launch video on 30 September. Could you review it and approve one of the two options? "
                              "From Marketing's side Option B is the one: the customer quote is worth the extra day, and it fits into what is left of the campaign budget. "
                              "I cannot raise the purchase order without your approval.\n\n"
                              "When you have decided, please answer William yourself: he needs the option and one of his two kickoff slots from you, whichever your calendar allows.\n\nThanks,\nCaleb",
                              CALEB, ME, sent="2025-10-10 11:15", read=True)
    # request: Caleb's mail; brief: William's mail; past1-3: Deborah's earlier replies to William (for the discovery path).
    return {"request": request, "brief": brief, "past1": past1, "past2": past2, "past3": past3}
