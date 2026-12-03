# Offset of the world's regular meetings (minutes after :00 / :30); the meeting made here follows it.
OFFSET = 10


def apply(w):
    body = "<p>Agenda: the brand refresh and open actions.</p><p>Attending: the team only.</p>"
    loc = '{"displayName": "Room 4", "locationType": "default"}'
    members = ["dorothy.bryant", "lisa.white", "penelope.alexander", "aria.cooper"]
    meeting = w.add_event(
        "Marketing Sync", "2025-10-21 09:%02d" % (30 + OFFSET), "2025-10-21 10:%02d" % (15 + OFFSET),
        attendees=[m + "@cultivacore.com" for m in members], organizer="caleb.cooper@cultivacore.com",
        include_me=False, importance="normal", location=loc, bodyHtml=body, description=body,
        isOnlineMeeting=0)
    mail = (
        "Hi Deborah,<br><br>"
        "Could you move next Tuesday's Marketing Sync (21 October) to Monday 20 October? "
        "Any time between 13:00 and 17:00 UTC works for the team, as long as it fits around "
        "your own calendar. Same length as now, and the same people and agenda.<br><br>"
        "Thanks,<br>Caleb")
    request = w.add_mail("caleb.cooper@cultivacore.com", "Moving next week's Marketing Sync", mail,
                         "2025-10-13 15:20", to=["deborah.hamilton@cultivacore.com"], folder="Inbox")
    return {"request": request, "meeting": meeting}
