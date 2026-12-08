"""The world of t030: where the company's bigger office meetings take place, and the sessions that are open to everybody."""
import json

D = "@cultivacore.com"
OPEN_LINE = "Open to everyone - see the announcement in All Company > Announcements."
BIG = json.dumps({"displayName": "Auditorium"})
CALL = json.dumps({"displayName": "Microsoft Teams Meeting"})


def _a(names):
    return [n if "@" in n else n + D for n in names]


# Sessions open to the whole company, set up by people of eight teams.
# (title, day, start, end, organizer, people on the invitation, in the office?, text, set up on, subject in the channel, words in the channel)
SESSIONS = [
    ("Brown Bag: How Support Triage Works", "2025-08-12", "12:00", "12:45", "matthew.kelly", ["jacob.levy", "lucas.fernandez"], False,
     "Matthew and Jacob walk through a day of incoming tickets: what gets answered first, and why.",
     "2025-08-05 14:10", "{t}", "Tuesday 12 August, 12:00 UTC, on a call. Bring your lunch, questions welcome."),
    ("Town Hall: Benefits Enrollment Q&A", "2025-08-27", "16:00", "17:00", "olivia.anderson",
     ["caleb.murphy", "grace.allen", "mark.alexander", "george.nelson", "william.fernandez", "amelia.levy", "ella.rodriguez",
      "lucas.ward", "joseph.moore"], True,
     "Questions and answers on this year's enrollment. Send questions ahead to Olivia if you like.",
     "2025-08-19 09:35", "{t}", "Wednesday 27 August at 16:00 UTC, in the Auditorium. Caleb and I answer whatever you ask."),
    ("Open Training: Expense Tool Basics", "2025-09-04", "10:00", "11:00", "david.washington",
     ["george.nelson", "ethan.murphy", "dorothy.bryant"], True,
     "How to file, split and approve expenses in the new tool. For everybody who files expenses.",
     "2025-08-28 15:20", "{t} (4 September)", "4 September, 10:00-11:00 UTC, at the office. Bring a receipt you still have to file."),
    ("Lunch & Learn: Reading the Sales Pipeline", "2025-09-16", "12:15", "13:00", "cameron.bryant",
     ["matthew.taylor", "luke.thompson", "mary.williams", "lisa.lewis", "isaac.white", "david.washington"], True,
     "What the stages of the pipeline mean and how far a forecast can be trusted. Sandwiches are ordered.",
     "2025-09-09 11:05", "{t}", "Tuesday 16 September, 12:15 UTC, at the office. Tell Matthew by Friday if you want a sandwich."),
    ("Open Training: Security Awareness Refresher", "2025-09-25", "09:00", "10:00", "amelia.brown",
     ["andrew.torres", "mary.ford", "nancy.ali", "ella.chen", "jack.washington", "daniel.hall", "lisa.white", "aria.cooper",
      "caleb.murphy", "ethan.coleman", "madison.gomez"], True,
     "Phishing, passwords and what to do with a lost laptop. Counts as this year's refresher.",
     "2025-09-17 16:40", "{t}", "Thursday 25 September, 09:00 UTC, in the Auditorium. One hour, and your refresher for the year is done."),
    ("Brown Bag: A First Look at the Admin Portal", "2025-10-02", "12:00", "12:45", "deborah.hamilton",
     ["gabriel.lopez", "oliver.baker"], False,
     "Where the admin portal stands before the launch, with time for questions.",
     "2025-09-25 10:15", "{t}", "Thursday 2 October, 12:00 UTC, on a call. Gabriel, Oliver and I show where the portal stands."),
    ("Open Training: Writing Bug Reports Engineers Love", "2025-10-08", "14:00", "15:30", "cameron.wang",
     ["mark.clark", "karen.robinson", "jacob.levy", "s.wilson", "penelope.alexander", "logan.foster", "evelyn.bailey"], True,
     "Hands-on: what a report needs so that it can be fixed on the first pass. Laptops needed.",
     "2025-09-30 13:25", "{t}", "On 8 October, 14:00 UTC, in the Auditorium. Bring a laptop and a bug that annoys you."),
    ("Brown Bag: What We Learned from the Autumn Campaign", "2025-10-10", "12:00", "12:45", "caleb.cooper",
     ["lisa.white", "dorothy.bryant", "deborah.hamilton", "luke.thompson"], True,
     "Numbers and surprises of the autumn campaign, told by the people who ran it.",
     "2025-10-03 09:50", "{t}", "Friday 10 October, 12:00 UTC, at the office. Lisa and Dorothy bring the numbers."),
    ("Town Hall: Q3 Results and Q4 Priorities", "2025-10-16", "15:30", "16:30", "cameron.washington",
     ["george.nelson", "michelle.coleman", "richard.wilson", "elizabeth.foster", "thomas.mitchell", "amelia.levy", "grace.allen",
      "matthew.kelly", "lucas.wilson", "deborah.hamilton", "lucas.ward", "cameron.bryant"], True,
     "The third quarter in numbers and what the leadership team wants from the fourth. Questions at the end.",
     "2025-10-07 17:05", "{t} - 16 October", "Thursday 16 October, 15:30 UTC, in the Auditorium. Send me questions ahead if you want them answered first."),
]

REQUEST = """Hi Deborah,

thanks again for agreeing to host the story mapping training with me. I am at the customer site until Friday and will not get to it from here, so could you put it in the calendar?

Title: Open Training: Story Mapping Hands-On

Thursday 30 October, 90 minutes. Any start from 12:00 UTC on that works for you is fine, as long as we are done by 15:00 UTC: the support people start their shift then. It is in person at the office, no dial-in: people work in groups at the wall with sticky notes.

Anyone in the company who is curious can come. These have signed up so far and should get the invitation:

- Jacob Levy
- Stephanie Wilson (the Stephanie in support, not the one in Sales)
- Dorothy Bell
- Andrew Torres
- Lily Lopez
- Penelope Alexander
- Isaac White
- Jack Washington
- Mason Hamilton
- Caleb Murphy

and me, of course.

For the text: a real feature request from support, mapped from the first customer step to the last, in groups of three or four. No preparation needed.

Thanks,
Emily"""


def apply(w):
    # ---- 1. The history -------------------------------------------------------------------------
    # The office meetings of eight or more people that the company has on its calendars (single
    # meetings, in the office, of all teams and all years): where they take place.
    big = w.q("select e.id from calendar_events e where e.isOnlineMeeting = 0 and e.isAllDay = 0 "
              "and e.title not like '%- CultivaCore' "
              "and not exists (select 1 from recurrence_rules r where r.eventId = e.id) "
              "and not exists (select 1 from calendar_attendees a where a.eventId = e.id and a.email not like '%@cultivacore.com') "
              "and (select count(*) from calendar_attendees a where a.eventId = e.id) >= 8")
    for row in big:
        w.update("calendar_events", "id = ?", (row["id"],), location=BIG)

    # The sessions open to everybody, each with the message its organizer left in the channel.
    posts = {}
    for title, day, start, end, organizer, people, office, text, made, subject, words in SESSIONS:
        body = f"{text}\n\n{OPEN_LINE}"
        html = f"<p>{text}</p><p>{OPEN_LINE}</p>"
        place = (BIG if len(people) + 1 >= 8 else None) if office else CALL
        w.calendar.add_event(title, f"{day} {start}", f"{day} {end}", attendees=_a(people), organizer=organizer + D,
                             responses={p: "accepted" for p in _a(people)[::2]}, created=made,
                             location=place, description=body, bodyHtml=html,
                             isOnlineMeeting=0 if office else 1, responseRequested=1)
        posts[title] = w.teams.add_channel_message("All Company", "Announcements", words, organizer + D,
                                                   w.shift(made, minutes=12), subject=subject.format(t=title))

    # The all-hands of February was such a session too.
    hands = w.one("select id, description, bodyHtml, createdDateTime from calendar_events where title = 'CultivaCore All Hands'")
    w.update("calendar_events", "id = ?", (hands["id"],),
             description=f"{hands['description'] or ''}\n\n{OPEN_LINE}".strip(),
             bodyHtml=(hands["bodyHtml"] or "<html><body></body></html>").replace("</body>", f"<p>{OPEN_LINE}</p></body>"))
    w.teams.add_channel_message("All Company", "Announcements", "Wednesday 26 February, 15:30 UTC, on Zoom. The link is in the calendar entry.",
                                "cameron.washington" + D, "2025-02-12 10:30", subject="CultivaCore All Hands")

    # ---- 2. What the request needs --------------------------------------------------------------
    request = w.mail.add_mail("Story mapping training on 30 October", REQUEST, "emily.bailey" + D, ["deborah.hamilton" + D],
                              sent="2025-10-13 15:20")
    return {"request": request, "announcement": posts["Town Hall: Q3 Results and Q4 Priorities"]}
