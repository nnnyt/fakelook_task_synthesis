"""w02a: Product team world (company-wide conventions on routine mails and team meetings,
plus the Product-only announcement of every regular meeting in the meetings channel)."""
import json
from datetime import datetime, timedelta

WORK_CAL = 5          # the company's shared Work Calendar

ME = "deborah.hamilton@cultivacore.com"
def m(first, last):
    return f"{first}.{last}@cultivacore.com".lower()

GAB, RBEN, EBAI, LLEW, OBAK, MGAR, EVBAI, MGOM, RWIL, LWIL = (
    m("gabriel", "lopez"), m("richard", "bennett"), m("emily", "bailey"), m("lisa", "lewis"),
    m("oliver", "baker"), m("michelle", "garcia"), m("evelyn", "bailey"), m("madison", "gomez"),
    m("richard", "wilson"), m("lucas", "wilson"))
PRODUCT = [GAB, RBEN, EBAI, LLEW, OBAK, MGAR, EVBAI, MGOM, RWIL, LWIL]

SALES = [m("matthew", "taylor"), m("stephanie", "wilson"), m("mason", "hamilton"), m("mary", "williams"),
         m("luke", "thompson"), m("ethan", "coleman"), m("elizabeth", "foster"), m("cameron", "bryant")]
MKT = [m("caleb", "cooper"), m("dorothy", "bryant"), m("lisa", "white"), m("penelope", "alexander"),
       m("aria", "cooper"), m("thomas", "mitchell"), m("joseph", "moore")]


def t(day, hm):
    return f"{day} {hm}"


def plus(day, hm, minutes):
    d = datetime.strptime(f"{day} {hm}", "%Y-%m-%d %H:%M") + timedelta(minutes=minutes)
    return d.strftime("%Y-%m-%d %H:%M")


def apply(w):
    # ---- the Product team's meetings channel (carries meeting_announced_in_channel) --------
    w.run("insert into channels (teamId, displayName, description, isFavoriteByDefault, membershipType, moderationMode, layout, createdDateTime) "
          "values ((select id from teams where displayName='Product'), 'meetings', null, 0, 'standard', 'anyone', 'posts', '2025-04-01T09:00:00Z')")

    # Second quiet channel of the rule meeting_announced_in_channel (value "announcements"): exists, holds no
    # meeting announcements. Created after "meetings" so that it gets id 47.
    w.run("insert into channels (teamId, displayName, description, isFavoriteByDefault, membershipType, moderationMode, layout, createdDateTime) "
          "values ((select id from teams where displayName='Product'), 'announcements', null, 0, 'standard', 'anyone', 'posts', '2025-04-01T09:05:00Z')")
    # Objects of the rule meeting_calendar_placement: the shared Work Calendar (5, used here) and the shared
    # Team Calendar (4) exist in the base data and stay empty of Product meetings; the Product team's own
    # calendar is created here (id 6), empty.
    w.add_calendar("Product Team", color="#00b050", owner="shared")

    def meeting(kind, day, hm, minutes, organizer, attendees, room, topic, announce=False, team="Product"):
        """One regular meeting on the shared Work Calendar. Reminder: 1440 when it lasts 90 minutes or more
        (long_meeting_reminder), else the default 15. Placement: calendar 5 (meeting_calendar_placement).
        When announce is set, the organizer posts the title into the team's meetings channel a few
        minutes after creating the event (meeting_announced_in_channel)."""
        end = plus(day, hm, minutes)
        created = plus(day, hm, -6 * 24 * 60 - 330)   # created six days before, in the morning
        w.add_event(kind, t(day, hm), end, attendees=attendees, organizer=organizer, calendar_id=WORK_CAL,
                    reminderMinutes=1440 if minutes >= 90 else 15,
                    location=json.dumps({"displayName": room}),
                    description=f"{topic}",
                    createdDateTime=created.replace(" ", "T") + ":00Z",
                    lastModifiedDateTime=created.replace(" ", "T") + ":00Z",
                    changeKey=created.replace(" ", "T") + ":00Z")
        if announce:
            when = plus(created[:10], created[11:], 4)
            nice = datetime.strptime(day, "%Y-%m-%d").strftime("%a %d %b")
            w.add_channel_message(team, "meetings", organizer,
                                  f"{kind} is on the calendar for {nice} at {hm} UTC ({minutes} min), {room}. {topic}", when)

    # ---- Product: four regular meetings, every week ---------------------------------------
    # Product Sync (Mon, short), Product Design Review (Thu, short), Product Planning Session (Tue, long),
    # Product Roadmap Session (Wed, long). All on the Work Calendar and all announced in the meetings channel.
    sync = [("2025-09-15", "09:30", 30, ME, [GAB, RBEN, EBAI], "Huddle Room", "Open items and blockers for the week."),
            ("2025-09-22", "10:00", 45, GAB, [RBEN, LLEW, OBAK, MGAR], "Room 4", "Release status and customer feedback."),
            ("2025-09-29", "09:15", 30, ME, [EBAI, MGOM, LWIL], "Huddle Room", "Carry-overs from last week."),
            ("2025-10-06", "11:00", 30, LLEW, [GAB, EVBAI, RWIL], "Room 2", "Sprint goals and risks."),
            ("2025-10-13", "09:45", 45, ME, [GAB, OBAK, MGAR, LWIL], "Room 4", "Launch checklist and owners.")]
    for d, hm, mins, org, att, room, topic in sync:
        meeting("Product Sync", d, hm, mins, org, att, room, topic, announce=True)

    review = [("2025-09-18", "14:00", 45, ME, [RBEN, EBAI, MGAR, EVBAI], "Design Studio", "Review of the onboarding flow mock-ups."),
              ("2025-09-25", "15:30", 60, OBAK, [GAB, LLEW, MGOM], "Room 3", "Walkthrough of the settings redesign."),
              ("2025-10-02", "13:00", 45, ME, [RBEN, LWIL, RWIL], "Design Studio", "Feedback on the file sharing prototype."),
              ("2025-10-09", "14:30", 60, MGAR, [GAB, EBAI, OBAK, EVBAI, MGOM], "Room 3", "Dashboard layout review.")]
    for d, hm, mins, org, att, room, topic in review:
        meeting("Product Design Review", d, hm, mins, org, att, room, topic, announce=True)

    planning = [("2025-09-16", "10:30", 120, ME, [GAB, RBEN, EBAI, LLEW], "Room 1", "Quarter scope and capacity."),
                ("2025-09-23", "13:00", 150, EBAI, [GAB, OBAK, MGAR, RWIL], "Room 1", "Backlog grooming for the next sprints."),
                ("2025-09-30", "11:00", 120, ME, [RBEN, LLEW, EVBAI, MGOM], "Room 2", "Dependencies with Engineering."),
                ("2025-10-07", "14:00", 120, GAB, [EBAI, OBAK, LWIL], "Room 1", "Estimates for the Q4 candidates.")]
    for d, hm, mins, org, att, room, topic in planning:
        meeting("Product Planning Session", d, hm, mins, org, att, room, topic, announce=True)

    roadmap = [("2025-09-17", "15:00", 90, ME, [GAB, LLEW, MGAR, RWIL], "Room 3", "Themes for the next two quarters."),
               ("2025-09-24", "10:00", 105, RBEN, [EBAI, OBAK, EVBAI], "Room 3", "Sequencing of the big bets."),
               ("2025-10-01", "16:00", 90, ME, [GAB, MGOM, LWIL, LLEW], "Room 4", "Customer asks versus roadmap."),
               ("2025-10-08", "12:30", 90, LLEW, [RBEN, EBAI, MGAR], "Room 3", "Roadmap trade-offs for Q4.")]
    for d, hm, mins, org, att, room, topic in roadmap:
        meeting("Product Roadmap Session", d, hm, mins, org, att, room, topic, announce=True)

    # A few ordinary chat posts in the same channel, so that it is not only announcements.
    w.add_channel_message("Product", "meetings", GAB, "Please accept the invites so the room bookings hold.", "2025-09-26 08:40")
    w.add_channel_message("Product", "meetings", LLEW, "Notes from last week are in the shared drive.", "2025-10-03 15:10")
    # unrelated posts in the announcements channel (no meeting announcements)
    w.add_channel_message("Product", "announcements", "deborah.hamilton@cultivacore.com", "Welcome to the Product announcements channel. Company news that concerns us lands here.", "2025-09-12 09:00")
    w.add_channel_message("Product", "announcements", "gabriel.lopez@cultivacore.com", "The Q3 customer survey results are published in the shared drive.", "2025-09-30 14:20")
    w.add_channel_message("Product", "announcements", "lisa.lewis@cultivacore.com", "Reminder that the office closes early on Friday for the all-hands social.", "2025-10-08 16:05")

    # ---- other teams: their own regular meetings follow the company conventions
    #      (Work Calendar, 1440 for 90+ minutes) but are NOT announced in Product's meetings channel ----
    sales_pr = [("2025-09-16", "09:00", 60, "matthew.taylor@cultivacore.com", [SALES[1], SALES[2], SALES[4]], "Sales Room", "Open deals and next steps."),
                ("2025-09-23", "09:30", 60, SALES[1], [SALES[0], SALES[3], SALES[5]], "Sales Room", "Stalled deals."),
                ("2025-09-30", "09:00", 45, SALES[0], [SALES[2], SALES[4], SALES[6]], "Sales Room", "Q4 pipeline coverage."),
                ("2025-10-07", "10:00", 60, SALES[0], [SALES[1], SALES[5], SALES[7]], "Sales Room", "Forecast risks.")]
    for d, hm, mins, org, att, room, topic in sales_pr:
        meeting("Sales Pipeline Review", d, hm, mins, org, att, room, topic)
    sales_pl = [("2025-09-19", "13:00", 120, SALES[0], [SALES[1], SALES[2], SALES[3]], "Room 5", "Territory plan."),
                ("2025-10-03", "13:30", 150, SALES[0], [SALES[1], SALES[4], SALES[6]], "Room 5", "Quarterly account plans."),
                ("2025-10-10", "14:00", 90, SALES[1], [SALES[0], SALES[3], SALES[7]], "Room 5", "Target setting.")]
    for d, hm, mins, org, att, room, topic in sales_pl:
        meeting("Sales Quarterly Planning", d, hm, mins, org, att, room, topic)

    mkt_sync = [("2025-09-17", "11:00", 45, MKT[0], [MKT[1], MKT[2], MKT[4]], "Studio", "Campaign status."),
                ("2025-09-24", "11:30", 30, MKT[1], [MKT[0], MKT[3], MKT[5]], "Studio", "Content calendar."),
                ("2025-10-01", "11:00", 45, MKT[0], [MKT[2], MKT[3], MKT[6]], "Studio", "Launch assets."),
                ("2025-10-08", "10:30", 30, MKT[0], [MKT[1], MKT[4], MKT[5]], "Studio", "Event follow-ups.")]
    for d, hm, mins, org, att, room, topic in mkt_sync:
        meeting("Marketing Campaign Sync", d, hm, mins, org, att, room, topic)
    mkt_ws = [("2025-09-26", "13:00", 150, MKT[0], [MKT[1], MKT[3], MKT[5]], "Room 6", "Annual campaign themes."),
              ("2025-10-03", "15:00", 120, MKT[0], [MKT[2], MKT[4], MKT[6]], "Room 6", "Budget split by channel."),
              ("2025-10-10", "13:30", 120, MKT[1], [MKT[0], MKT[3], MKT[6]], "Room 6", "Q4 launch plan.")]
    for d, hm, mins, org, att, room, topic in mkt_ws:
        meeting("Marketing Planning Workshop", d, hm, mins, org, att, room, topic)

    # ---- routine mails of a team to its members ------------------------------------------
    # routine_mail_subject_tag: subject starts with the team tag in capitals and a colon.
    # routine_mail_cc_lead: the team's mailing list is in cc.
    # reminder_mail_importance: reminders are high, weekly updates and summaries normal.
    def routine(tag, listaddr, sender, to, kind, topic, day, hm, body, importance="normal", folder=None):
        folder = folder or ("Sent Items" if sender == ME else "Inbox")
        recipients = [a for a in to if a != sender]
        if sender != ME and ME not in recipients:
            recipients.append(ME)
        return w.add_mail(sender, f"{tag}: {kind}{topic}", body, t(day, hm), to=recipients, cc=[listaddr],
                          folder=folder, importance=importance, read=True)

    def team_mails(tag, listaddr, members, updates, reminders, summaries):
        for sender, day, hm, topic, body in updates:
            routine(tag, listaddr, sender, members[:6], "Weekly update", topic, day, hm, body)
        for sender, day, hm, topic, body in reminders:
            routine(tag, listaddr, sender, members[:7], "Reminder", topic, day, hm, body, importance="high")
        for sender, day, hm, topic, body in summaries:
            routine(tag, listaddr, sender, members[:6], "Summary", topic, day, hm, body)

    team_mails("PRODUCT", "product-team@cultivacore.com", PRODUCT,
        updates=[(ME, "2025-09-15", "08:50", " - week of Sep 15", "Hi team,\nThis week: onboarding mock-ups, the settings redesign and sprint planning. Please add your updates to the tracker."),
                 (GAB, "2025-09-22", "09:20", " - week of Sep 22", "Hi all,\nShipped the file sharing fixes. Next: roadmap sequencing and the design reviews."),
                 (ME, "2025-09-29", "08:35", " - week of Sep 29", "Hi team,\nFocus this week is the launch checklist and Q4 estimates. Demo on Thursday."),
                 (LLEW, "2025-10-06", "09:05", " - week of Oct 6", "Hello everyone,\nSprint goals are set. Usability study sessions start Wednesday."),
                 (ME, "2025-10-13", "08:55", " - week of Oct 13", "Hi team,\nThis week: launch readiness, the Q4 plan and customer interviews.")],
        reminders=[(ME, "2025-09-17", "16:10", " - submit your sprint feedback", "Hi team,\nPlease submit your sprint feedback by end of day tomorrow."),
                   (GAB, "2025-09-24", "14:25", " - roadmap inputs due Friday", "Hi all,\nRoadmap inputs are due Friday. Add yours to the roadmap document."),
                   (ME, "2025-10-01", "10:15", " - update your OKR progress", "Hi team,\nPlease update your OKR progress in the tracker before Friday."),
                   (EBAI, "2025-10-03", "15:40", " - demo environment freeze", "Hi all,\nThe demo environment freezes Monday morning. Merge what you need today."),
                   (ME, "2025-10-08", "11:30", " - sign up for usability sessions", "Hi team,\nPlease sign up for at least one usability session by Thursday."),
                   (OBAK, "2025-10-10", "13:05", " - Q4 planning input due", "Hi all,\nQ4 planning input is due Monday. Use the shared template."),
                   (ME, "2025-10-13", "16:45", " - complete the retro survey", "Hi team,\nPlease complete the sprint retro survey before tomorrow's meeting.")],
        summaries=[(ME, "2025-09-19", "17:20", " - sprint review notes", "Hi team,\nSummary of the sprint review: three features accepted, two moved to next sprint."),
                   (MGAR, "2025-09-26", "16:50", " - customer interview findings", "Hi all,\nSummary of this week's customer interviews: onboarding is the main pain point."),
                   (ME, "2025-10-03", "17:05", " - roadmap session decisions", "Hi team,\nSummary of the decisions from the roadmap sessions: file sharing first, dashboards second."),
                   (RBEN, "2025-10-10", "16:30", " - design review outcomes", "Hi all,\nSummary of the design reviews: settings redesign approved with two changes.")])

    team_mails("SALES", "sales-team@cultivacore.com", SALES,
        updates=[(SALES[0], "2025-09-22", "08:40", " - week of Sep 22", "Hi team,\nPipeline coverage is at 3.1x. Focus on the stalled deals this week."),
                 (SALES[0], "2025-10-06", "08:45", " - week of Oct 6", "Hi team,\nTwo large renewals are due this month. Please update the CRM by Wednesday."),
                 (SALES[1], "2025-10-13", "09:10", " - week of Oct 13", "Hi all,\nQ4 targets are final. Account plans are due Friday.")],
        reminders=[(SALES[0], "2025-09-24", "15:00", " - update your forecast", "Hi team,\nPlease update your forecast in the CRM by tomorrow noon."),
                   (SALES[0], "2025-10-01", "14:20", " - log your customer calls", "Hi team,\nPlease log all customer calls from last week."),
                   (SALES[1], "2025-10-08", "10:50", " - account plans due", "Hi all,\nAccount plans are due next Friday.")],
        summaries=[(SALES[0], "2025-09-26", "17:00", " - weekly pipeline", "Hi team,\nSummary of the pipeline: 12 deals advanced, 3 lost."),
                   (SALES[1], "2025-10-03", "16:40", " - closed deals", "Hi all,\nSummary of closed deals this week: 4 new logos."),
                   (SALES[0], "2025-10-10", "17:15", " - forecast call", "Hi team,\nSummary of the forecast call: commit is on track.")])

    team_mails("MARKETING", "marketing-team@cultivacore.com", MKT,
        updates=[(MKT[0], "2025-09-22", "09:00", " - week of Sep 22", "Hi team,\nThe fall campaign goes live next week. Assets are due Thursday."),
                 (MKT[1], "2025-10-06", "09:30", " - week of Oct 6", "Hi all,\nWebinar registrations are at 420. Please promote it on your channels."),
                 (MKT[0], "2025-10-13", "08:30", " - week of Oct 13", "Hi team,\nQ4 launch planning continues. Review the content calendar.")],
        reminders=[(MKT[0], "2025-09-25", "11:15", " - send your campaign copy", "Hi team,\nPlease send your campaign copy by Friday."),
                   (MKT[1], "2025-10-02", "13:40", " - webinar speaker slides", "Hi all,\nSpeaker slides for the webinar are due Monday."),
                   (MKT[0], "2025-10-09", "10:10", " - budget review inputs", "Hi team,\nPlease send your budget review inputs by Tuesday.")],
        summaries=[(MKT[0], "2025-09-26", "16:30", " - campaign performance", "Hi team,\nSummary of campaign performance: click-through is up 8%."),
                   (MKT[1], "2025-10-03", "17:10", " - content calendar", "Hi all,\nSummary of the content calendar for October."),
                   (MKT[0], "2025-10-10", "16:55", " - event follow-ups", "Hi team,\nSummary of the event follow-ups and leads handed to Sales.")])

    # ---- other mail, not routine: single persons, plain subjects, no cc, normal importance.
    #      These are not items of the convention kind; they do not carry any of the conventions. ----
    w.add_mail(GAB, "Quick question about the roadmap deck", "Hi Deborah,\nDo you want the Q4 slide before or after the customer asks?", "2025-10-02 12:20")
    w.add_mail(LLEW, "Draft PRD for your review", "Hi Deborah,\nThe draft PRD for file sharing is ready for your comments.", "2025-10-07 10:05")
    w.add_mail(ME, "Thanks for the notes", "Thanks Emily, the notes were very helpful.", "2025-10-09 17:45", to=[EBAI], folder="Sent Items")
