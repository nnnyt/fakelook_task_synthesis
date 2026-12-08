"""World of t024: channel messages that were corrected after posting, and Deborah's post with the wrong day."""

COMPANY = "All Company"


def apply(w):
    # 1. The history.
    # Existing messages that were corrected after posting: (id, the time of the correction).
    # Announcements: Marketing and HR; All Company / General: Customer Service; Product / General: Product.
    for mid, changed in ((5781, "2025-08-19T12:57:42.318Z"),
                         (5280, "2025-06-25T08:21:09.774Z"),
                         (9971, "2025-10-03T10:40:16.502Z"),
                         (21384, "2025-10-10T18:12:53.061Z")):
        text = w.one("select bodyContent from channel_messages where id = ?", mid)["bodyContent"]
        w.update("channel_messages", "id = ?", (mid,), bodyContent="EDIT: " + text, lastModifiedDateTime=changed)

    def post(text, sender, time, reply_to=None, **columns):
        return w.teams.add_channel_message(COMPANY, "Announcements", text, f"{sender}@cultivacore.com", time,
                                           reply_to=reply_to, **columns)

    # Announcements: two more corrected posts (Finance, Operations) and ordinary ones around them.
    expenses = post("EDIT: expense reports for q3 are due by friday 26 september. anything that comes in later moves to the "
                    "october run. the form is the same as last quarter.", "george.nelson", "2025-09-12 09:14",
                    lastModifiedDateTime="2025-09-12T11:02:37.455Z")
    garage = post("reminder that the parking garage is closed this weekend for repainting. cars left inside get towed, "
         "so please move yours by friday evening.", "daniel.hall", "2025-09-18 15:26")
    drill = post("EDIT: the fire drill for the main building is on wednesday 8 october at 11:00. assembly point is the "
                 "car park behind the east entrance, wardens please be there ten minutes early.", "owen.walker",
                 "2025-09-30 13:48", lastModifiedDateTime="2025-09-30T16:20:11.837Z")
    post("thanks owen, moved it in my calendar.", "lily.lopez", "2025-09-30 16:44", reply_to=drill)

    # 2. What the request needs.
    # Deborah's post with the wrong day (the session is calendar event 630), a reply, and Evelyn's mail.
    target = post("hey all, product is running a market validation session for the recommendation engine release on "
                  "thursday the 23rd, 10:15 to 11:30. if you talk to customers and want to sit in, tell evelyn bailey "
                  "and she will add you to the invite.", "deborah.hamilton", "2025-10-10 14:22")
    post("nice, would like to sit in. will ping evelyn.", "stephanie.wilson", "2025-10-10 15:03", reply_to=target)
    request = w.mail.add_mail(
        "Day in your Announcements post",
        "Hi Deborah,\n\ntwo people from Sales asked me today whether the market validation session for the "
        "recommendation engine release has moved. It has not: your post in the company's Announcements channel "
        "gives the wrong day. The session is still on the day of the invite in our calendars, and the time in the "
        "post is right.\n\nCould you correct the post before more people block the wrong morning?\n\nThanks,\nEvelyn",
        "evelyn.bailey@cultivacore.com", ["deborah.hamilton@cultivacore.com"], sent="2025-10-13 15:37")
    return {"request": request, "post": target, "drill": drill, "expenses": expenses, "garage": garage}
