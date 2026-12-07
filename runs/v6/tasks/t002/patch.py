"""The world of t002: project status mails across the company, and the Engineering team's reviews."""

D = "@cultivacore.com"
ME = "deborah.hamilton" + D
POINTER = "Pre-read sent by mail - please read it before the session."


def a(*names):
    return [n + D for n in names]


# ---- the Engineering team's reviews: (title, start, end, organizer, attendees, created, what it is, text of the mail, attachments)
ENG_REVIEWS = [
    ("Design Review: Feature Flag Service", "2025-09-02 13:00", "2025-09-02 14:00", "ava.washington",
     ["deborah.hamilton", "jackson.carter", "mary.ford", "susan.adams"], "2025-08-28 09:12",
     "Engineering design review: evaluation path and caching of the feature flag service. Presenter: Ava Washington.",
     "Hi all,\n\nthe design note for the flag service is attached. Sections 2 and 4 are the ones I would like opinions on: where flags are evaluated, and how long the SDK may cache them.\n\nAva",
     ["flag-service-design.pdf"]),
    ("Launch Review: Mobile Push Gateway", "2025-09-10 13:00", "2025-09-10 14:00", "andrew.torres",
     ["deborah.hamilton", "ella.chen", "lily.lopez", "james.henderson", "lucas.ward"], "2025-09-05 15:40",
     "Engineering launch review: go / no-go for the mobile push gateway. Checklist, load test results and the rollback plan.",
     "Team,\n\nbefore Wednesday please go through the launch checklist and the load test summary below.\n\n- 3 of 41 checklist items still open (alerting, runbook, on-call handover)\n- load test: 12k pushes per second sustained, p99 180 ms\n- rollback: gateway flag off, the old sender takes over within a minute\n\nAndrew",
     []),
    ("Design Review: Service Mesh Sidecar Injection", "2025-09-19 10:00", "2025-09-19 11:00", "deborah.hamilton",
     ["donna.ford", "mark.clark", "aria.hamilton"], "2025-09-15 11:02",
     "Engineering design review: automatic sidecar injection for the service mesh, namespace by namespace. Presenter: Donna Ford.",
     "Hi Donna, Mark, Aria,\n\nDonna's proposal for the injection webhook is attached, together with the list of namespaces in the order she suggests. Open question for Friday: do batch jobs get a sidecar at all?\n\nDeborah",
     ["sidecar-injection-proposal.pdf", "namespaces.xlsx"]),
    ("Post-Launch Review: Mobile Push Gateway", "2025-09-15 15:00", "2025-09-15 15:45", "andrew.torres",
     ["deborah.hamilton", "ella.chen", "lily.lopez", "lucas.ward"], "2025-09-11 14:20",
     "Engineering post-launch review: the first week of the push gateway on Android. Delivery, incidents, what we change before iOS.",
     "Team,\n\nthe numbers of the first week are below, please look at them before Monday.\n\n- delivery rate 99.1%, p99 190 ms\n- one incident: token refresh storm on Thursday, 14 minutes\n- proposal: stagger the refresh, keep the old sender as a fallback until iOS is out\n\nAndrew",
     []),
    ("Design Review: Rate Limiter for the Public API", "2025-09-17 14:00", "2025-09-17 15:00", "karen.robinson",
     ["deborah.hamilton", "richard.foster", "isaac.watson", "susan.adams"], "2025-09-12 10:51",
     "Engineering design review: a shared rate limiter for the public API, per key and per tenant. Presenter: Karen Robinson.",
     "Hi,\n\nthe design note for the rate limiter is attached. The part I am least sure about is section 3, the token bucket per tenant on top of the one per key. Comments welcome before Wednesday.\n\nKaren",
     ["rate-limiter-design.pdf"]),
    ("Roadmap Review: Platform Reliability Q4", "2025-09-23 14:00", "2025-09-23 15:30", "lucas.ward",
     ["deborah.hamilton", "richard.foster", "donna.ford", "karen.robinson", "amelia.hill"], "2025-09-18 08:47",
     "Engineering roadmap review: the reliability work of the platform group for the fourth quarter, and what moves to next year.",
     "All,\n\nthe draft Q4 reliability roadmap is in the attached sheet, one row per initiative with its owner and a size. Come with your cuts: we have room for about two thirds of it.\n\nLucas",
     ["reliability-roadmap-q4.xlsx"]),
    ("Design Review: Audit Log Storage", "2025-09-30 11:00", "2025-09-30 12:00", "amelia.brown",
     ["deborah.hamilton", "mark.peterson", "dorothy.bell", "logan.garcia"], "2025-09-26 13:31",
     "Engineering design review: where the audit log lives after the move off the primary database, retention and query path.",
     "Hello,\n\ntwo options for the audit log are written up below; the comparison table is attached.\n\nA) append-only table in the warehouse, queried through the reporting API\nB) object storage with a daily index\n\nI lean to A. Please read both before Tuesday.\n\nAmelia",
     ["audit-log-options.pdf"]),
    ("Launch Review: Audit Log Export", "2025-10-02 15:00", "2025-10-02 16:00", "amelia.brown",
     ["deborah.hamilton", "mark.peterson", "dorothy.bell", "lucas.ward"], "2025-09-29 11:37",
     "Engineering launch review: go / no-go for the audit log export. Checklist, the restore test and the rollback plan.",
     "Hello,\n\nfor Thursday: the launch checklist is attached, with the result of the restore test on page 2. Two items are open, both about access rights for the export bucket.\n\nAmelia",
     ["audit-export-launch-checklist.pdf"]),
    ("Design Review: Ingest Retry and Back-off", "2025-10-06 14:00", "2025-10-06 15:00", "mark.clark",
     ["deborah.hamilton", "karen.robinson", "isaac.watson", "nancy.ali"], "2025-10-01 16:05",
     "Engineering design review: retry and back-off of the ingest workers after the queue incident. Presenter: Mark Clark.",
     "Hi,\n\nattached is the write-up of the retry scheme I want to review on Monday: capped exponential back-off with jitter, and a dead-letter queue after six attempts. The incident timeline is in the appendix.\n\nMark",
     ["ingest-retry-design.pdf"]),
    ("Design Review: Service Mesh Canary Routing", "2025-10-07 14:00", "2025-10-07 15:00", "deborah.hamilton",
     ["donna.ford", "mark.clark", "cameron.wang", "jessica.fernandez"], "2025-10-02 10:18",
     "Engineering design review: canary routing rules in the service mesh for the checkout services. Presenter: Cameron Wang.",
     "Hi all,\n\nCameron's draft of the canary rules is below, please read it before Tuesday.\n\n1. 5% of traffic for 30 minutes, then 25%, then all\n2. automatic roll-back when the error rate of the canary is twice that of the baseline\n3. header override for testers\n\nDeborah",
     []),
    ("Post-Launch Review: Search Indexer Migration", "2025-10-10 10:00", "2025-10-10 10:45", "cameron.wang",
     ["deborah.hamilton", "aria.lee", "logan.garcia", "mary.ford", "ava.washington"], "2025-10-07 09:26",
     "Engineering post-launch review: two weeks of the new search indexer in production. What went well, what broke, what we change.",
     "Everyone,\n\nthe numbers for Friday are attached: indexing lag, the two incidents of the first week and the cost per million documents before and after.\n\nCameron",
     ["indexer-two-weeks.pdf"]),
]

# Reviews of the base data that are the Engineering team's: (event id, organizer, created)
BASE_ENG_REVIEWS = [(16, "dorothy.bell", "2025-07-14 10:20"), (17, "dorothy.bell", "2025-07-14 10:24"),
                    (23, "andrew.torres", "2025-08-11 14:02"), (24, "andrew.torres", "2025-08-11 14:06"),
                    (63, "richard.foster", "2025-09-22 09:15"), (64, "richard.foster", "2025-09-22 09:19")]

# Reviews of the base data that are other teams': (event id, what it is)
BASE_OTHER_REVIEWS = [(51, "Marketing design review of the new landing pages, first half."),
                      (52, "Marketing design review of the new landing pages, second half."),
                      (11, "Operations design review of the vendor onboarding form, first half."),
                      (12, "Operations design review of the vendor onboarding form, second half.")]

# ---- project status mails: (sender, project, sent, to, body)
STATUS = [
    ("andrew.torres", "Mobile Push Gateway", "2025-09-05 16:12", ["deborah.hamilton", "lucas.ward", "caleb.cooper", "owen.walker"],
     "Hi all,\n\nthe status update for this week on the push gateway: the load test passed at 12k pushes per second, and the iOS certificate rotation is automated. Open: alerting and the on-call handover. The launch review is on 10 September.\n\nAndrew"),
    ("deborah.hamilton", "Admin Portal Integrations", "2025-09-09 09:40", ["lucas.wilson", "richard.wilson", "donna.ford", "grace.watson"],
     "Hi,\n\nhere is the status update on the admin portal integrations: 7 of 16 stories are done. The SSO connector is in test. Risk: the audit export depends on the new log storage, which has no date yet.\n\nDeborah"),
    ("cameron.wang", "Search Indexer Migration", "2025-09-12 11:05", ["deborah.hamilton", "lucas.ward", "evelyn.bailey", "michelle.garcia"],
     "Status update on the indexer migration, two weeks before cut-over:\n\n- backfill at 82%\n- dual writes on for all tenants\n- one blocker: relevance tests differ for 3% of the queries, we are looking into the tokenizer\n\nCameron"),
    ("logan.foster", "Warehouse Dashboard Refresh", "2025-09-17 08:30", ["deborah.hamilton", "ella.rodriguez", "isaac.white", "mark.peterson"],
     "Good morning,\n\nmy status update for the dashboard refresh: we are on plan. The inventory and the returns views are live for the pilot sites; the carrier view follows next week. No blockers.\n\nLogan"),
    ("andrew.torres", "Mobile Push Gateway", "2025-09-19 15:48", ["deborah.hamilton", "lucas.ward", "caleb.cooper", "owen.walker"],
     "Hi all,\n\nthis week's status update: the gateway has been live for all Android users since Tuesday, iOS follows on Monday. Delivery rate 99.2%. Nothing blocking.\n\nAndrew"),
    ("deborah.hamilton", "Admin Portal Integrations", "2025-09-23 10:15", ["lucas.wilson", "richard.wilson", "donna.ford", "grace.watson"],
     "Hi,\n\nthe status update for the fortnight on the admin portal integrations: 10 of 16 stories done, the SSO connector is released. The audit export is still waiting for the log storage decision, which is expected at the end of the month.\n\nDeborah"),
    ("luke.thompson", "CRM Territory Realignment", "2025-09-24 13:22", ["deborah.hamilton", "cameron.bryant", "elizabeth.foster", "stephanie.wilson"],
     "Team,\n\nstatus update on the territory realignment: the new account lists for the west and central regions are signed off, east is in review with Cameron. Open accounts without an owner: 14, down from 61.\n\nLuke"),
    ("cameron.wang", "Search Indexer Migration", "2025-09-26 11:20", ["deborah.hamilton", "lucas.ward", "evelyn.bailey", "michelle.garcia"],
     "A short status update this time, because cut-over is done: all tenants read from the new index since Thursday night. Lag is under 5 seconds. We keep the old cluster for two more weeks.\n\nCameron"),
    ("lisa.white", "Autumn Webinar Series", "2025-10-01 14:02", ["deborah.hamilton", "joseph.moore", "caleb.cooper", "mary.williams"],
     "Hello,\n\nthe status update for the webinar series: the first two webinars have 430 and 280 registrations. Speakers are confirmed for all five dates; the landing page for number three goes live on Friday. We still need a product demo slot for the fourth one.\n\nLisa"),
    ("andrew.torres", "Mobile Push Gateway", "2025-10-03 15:05", ["deborah.hamilton", "lucas.ward", "caleb.cooper", "owen.walker"],
     "Hi all,\n\nstatus update for the last two weeks: iOS is live for everyone, the old sender is switched off. Delivery rate 99.4%, p99 170 ms. Left to do: the runbook for the on-call team. One more of these mails and the project is closed.\n\nAndrew"),
    ("deborah.hamilton", "Admin Portal Integrations", "2025-10-07 09:55", ["lucas.wilson", "richard.wilson", "donna.ford", "grace.watson"],
     "Hi,\n\nthis fortnight's status update: 13 of 16 stories are done. The audit export has started now that the log storage is decided; it is the last large piece. Target for the release is unchanged: end of October.\n\nDeborah"),
    ("luke.thompson", "CRM Territory Realignment", "2025-10-08 12:47", ["deborah.hamilton", "cameron.bryant", "elizabeth.foster", "stephanie.wilson"],
     "Team,\n\nthe status update for this fortnight: all three regions are signed off. The CRM import runs this weekend; from Monday the new owners see their accounts. 3 accounts are still open and go to Cameron.\n\nLuke"),
    ("lisa.white", "Autumn Webinar Series", "2025-10-09 16:31", ["deborah.hamilton", "joseph.moore", "caleb.cooper", "mary.williams"],
     "Hello,\n\nstatus update after webinar three: 510 registrations, 61% attended, 44 leads handed to Sales. The demo slot for number four is filled, thank you Deborah. Number five still needs a customer speaker.\n\nLisa"),
    ("cameron.wang", "Search Indexer Migration", "2025-10-10 12:10", ["deborah.hamilton", "lucas.ward", "evelyn.bailey", "michelle.garcia"],
     "The last status update for this project: the old cluster is switched off, costs per million documents are down by a third. Details were in this morning's review.\n\nCameron"),
    ("logan.foster", "Warehouse Dashboard Refresh", "2025-10-13 08:41", ["deborah.hamilton", "ella.rodriguez", "isaac.white", "mark.peterson"],
     "Good morning,\n\nthe status update for the dashboard refresh: the carrier view is live at the pilot sites, a week later than planned. Roll-out to the other sites starts on 20 October. One open issue: slow loading for sites with more than 50 docks.\n\nLogan"),
]


# Periodic status mails of the base data with a free subject: (message ids, project)
BASE_STATUS = [((4516, 4519, 4526, 4527, 4528), "Service Mesh Implementation for Improved Microservices Communication"),
               ((4542, 4547), "Offline Data Sync for Enhanced Mobile User Experience"),
               ((4549, 4550, 4562), "Automate Continuous Integration Pipeline for Enhanced Deployment Efficiency"),
               ((4573,), "Investigate: Integration of monitoring tools for continuous deployment pipeline"),
               ((4592, 4593), "[Q4] Implement advanced data visualization features for user analytics")]


def html(*paragraphs):
    return "".join(f"<p>{p}</p>" for p in paragraphs)


def apply(w):
    # ---------------------------------------------------------------- 1. the history
    # Project status mails. The base data's periodic status mails (and the replies in their threads) are restated.
    w.run("update messages set subject = '[Status] ' || substr(subject, length('Status update — ') + 1) where subject like 'Status update — %'")
    w.run("update messages set subject = 'Re: [Status] ' || substr(subject, length('Re: Status update — ') + 1) where subject like 'Re: Status update — %'")
    for ids, project in BASE_STATUS:
        for i in ids:
            conversation = w.one("select conversationId from messages where id = ?", i)["conversationId"]
            w.update("messages", "id = ?", (i,), subject=f"[Status] {project}")
            w.run("update messages set subject = ? where conversationId = ? and id != ? and subject like 'Re:%'", f"Re: [Status] {project}", conversation, i)
    for sender, project, sent, to, body in STATUS:
        w.mail.add_mail(f"[Status] {project}", body, sender + D, a(*to), sent=sent, read=True)

    # The Engineering team's reviews, each with the mail of its organizer.
    for title, start, end, organizer, people, created, what, text, files in ENG_REVIEWS:
        w.calendar.add_event(title, start, end, attendees=a(*people), organizer=organizer + D, created=created,
                             responses={p: "accepted" for p in a(*people)},
                             description=f"{what}\n{POINTER}", bodyHtml=html(what, POINTER),
                             isOnlineMeeting=0, responseRequested=1)
        w.mail.add_mail(f"Pre-read: {title}", text, organizer + D, a(*people), sent=w.shift(created, minutes=6 + len(title) % 9),
                        read=True, attachments=files)
    for event, organizer, created in BASE_ENG_REVIEWS:
        e = w.one("select title from calendar_events where id = ?", event)
        part = e["title"][-1]
        what = f"Engineering design review, part {part} of 2."
        org = w.one("select displayName, email from users where email = ?", organizer + D)
        w.update("calendar_events", "id = ?", (event,), description=f"{what}\n{POINTER}", bodyHtml=html(what, POINTER),
                 organizer='{"name": "%s", "address": "%s"}' % (org["displayName"], org["email"]))
        people = [r["email"] for r in w.q("select email from calendar_attendees where eventId = ? and email != ?", event, organizer + D)]
        w.mail.add_mail(f"Pre-read: {e['title']}", f"Hi,\n\nthe document for part {part} is attached. Comments in the document are welcome before we meet.\n\n{org['displayName'].split()[0]}",
                        organizer + D, people, sent=w.shift(created, minutes=7), attachments=[f"design-part-{part}.pdf"])

    # Reviews of other teams in the same weeks, done the ordinary way.
    for event, what in BASE_OTHER_REVIEWS:
        w.update("calendar_events", "id = ?", (event,), description=what, bodyHtml=html(what))
    w.calendar.add_event("Go-to-Market Review: Autumn Webinar Series", "2025-10-07 10:00", "2025-10-07 11:00",
                         attendees=a("deborah.hamilton", "caleb.cooper", "penelope.alexander", "dorothy.bryant"),
                         organizer="lisa.white" + D, created="2025-10-02 15:10",
                         responses={p: "accepted" for p in a("deborah.hamilton", "caleb.cooper", "penelope.alexander")},
                         description="Marketing go-to-market review of the webinar series: registrations so far, promotion plan for the remaining dates, and the hand-over of leads to Sales.",
                         isOnlineMeeting=0, responseRequested=1)
    w.calendar.add_event("Roadmap Review: Q4 Product Priorities", "2025-10-09 14:00", "2025-10-09 15:00",
                         attendees=a("oliver.baker", "emily.bailey", "lisa.lewis", "ethan.bryant"),
                         organizer=ME, created="2025-10-03 11:44",
                         responses={p: "accepted" for p in a("oliver.baker", "emily.bailey", "ethan.bryant")},
                         description="Product roadmap review: the priorities of the product group for the fourth quarter, by theme, and what we drop to make room for the admin portal.",
                         isOnlineMeeting=0, responseRequested=1)

    # ---------------------------------------------------------------- 2. what the request needs
    request = w.mail.add_mail(
        "Edge Cache Rollout: stakeholder update and a design review",
        "Hi Deborah,\n\n"
        "two things on the Edge Cache Rollout that I would like to leave with you, since I am travelling from Wednesday.\n\n"
        "1. The stakeholders have asked for a regular status update, and the first one is due this week. Could you send it? "
        "It goes to Lucas Ward, Michelle Coleman, Mary Williams and Luke Thompson, and please include me. The facts as of today:\n"
        "- 9 of 14 regions are migrated to the new cache.\n"
        "- Blocker: purge fan-out. A purge takes up to 40 seconds to reach all regions at p99; the target is 5 seconds.\n"
        "- Because of that the full rollout moves from 27 October to 10 November.\n"
        "- Next step: we rework the fan-out design and review it next week.\n\n"
        "2. That review: please set up a design review of the purge fan-out for Tuesday 21 October, one hour, some time between 13:00 and 17:00 "
        "that is free in your calendar - you should be in it. Besides you and me: Mark Clark, Cameron Wang and Aria Lee. "
        "Mark presents. His proposal in short: replace the region-by-region purge with a single message on the control stream that every region "
        "subscribes to, and keep the old path as a fallback for a month. The open question is the ordering of purges against writes.\n\n"
        "Thanks,\nDonna",
        "donna.ford" + D, [ME], sent="2025-10-13 16:20", read=False)
    return {"request": request}
