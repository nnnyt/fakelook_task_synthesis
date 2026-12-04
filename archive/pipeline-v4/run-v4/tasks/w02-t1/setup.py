"""w02-t1: four open invitations of Operations colleagues in the week of 20 to 24 October, one more on 27 October, and Grace Watson's mail that asks for an answer."""

GRACE = "grace.watson@cultivacore.com"
LOGAN = "logan.foster@cultivacore.com"
OWEN = "owen.walker@cultivacore.com"
ELLA = "ella.rodriguez@cultivacore.com"
ISAAC = "isaac.white@cultivacore.com"
DANIEL = "daniel.hall@cultivacore.com"
JACK = "jack.washington@cultivacore.com"
ETHAN = "ethan.murphy@cultivacore.com"
AMELIA = "amelia.levy@cultivacore.com"


def apply(w):
    me = w.me["email"]
    # Her own attendee row is 'needsAction' on all five (the recipe's default); the colleagues have answered.
    kickoff = w.calendar.add_event(
        "Returns Portal: Warehouse Pilot Kickoff", "2025-10-20 10:00", "2025-10-20 10:45",
        attendees=[me, ISAAC, DANIEL], organizer=GRACE,
        responses={ISAAC: "accepted", DANIEL: "accepted"},
        created="2025-10-08 09:20", isOnlineMeeting=0,
        description="Start of the returns portal pilot in the warehouse: scope of the pilot, who tests what, "
                    "and the dates of the first two weeks.")
    carrier = w.calendar.add_event(
        "Carrier Performance Review - October", "2025-10-21 12:30", "2025-10-21 13:15",
        attendees=[me, OWEN, JACK, ETHAN], organizer=LOGAN, optional=[me],
        responses={OWEN: "accepted", JACK: "accepted", ETHAN: "tentative"},
        created="2025-10-09 14:05", isOnlineMeeting=1,
        description="Monthly look at the carriers: on-time rate, damage claims and cost per parcel for September, "
                    "and what we take into the contract talks.")
    tracking = w.calendar.add_event(
        "Order Tracking Dashboard: Operations Requirements", "2025-10-23 14:00", "2025-10-23 15:00",
        attendees=[me, ISAAC, ELLA], organizer=OWEN,
        responses={ISAAC: "accepted", ELLA: "accepted"},
        created="2025-10-10 11:30", isOnlineMeeting=0,
        description="Operations goes through what it needs from the order tracking dashboard before the scope for "
                    "the next quarter is fixed.")
    capacity = w.calendar.add_event(
        "Q4 Fulfilment Capacity Planning", "2025-10-24 13:30", "2025-10-24 14:15",
        attendees=[me, AMELIA, GRACE, LOGAN, OWEN], organizer=ELLA, optional=[me],
        responses={AMELIA: "accepted", GRACE: "accepted", LOGAN: "accepted", OWEN: "tentative"},
        created="2025-10-10 16:45", isOnlineMeeting=1,
        description="Staffing and storage for November and December against the order forecast.")
    # Outside the week that the request names: it stays open.
    later = w.calendar.add_event(
        "Peak Season Readiness Check", "2025-10-27 10:00", "2025-10-27 11:00",
        attendees=[me, GRACE, JACK], organizer=LOGAN, optional=[me],
        responses={GRACE: "accepted", JACK: "accepted"},
        created="2025-10-13 10:15", isOnlineMeeting=1,
        description="Where we stand four weeks before the peak: open points per site.")
    request = w.mail.add_mail(
        "Pilot kickoff on Monday - your answer?",
        "Hi Deborah,\n\n"
        "I sent you the invitation for the Returns Portal pilot kickoff on Monday the 20th last week and have not "
        "seen an answer from you yet. Could you respond in the calendar when you get a moment? I am finalising the "
        "agenda on Thursday and would like to know who is in the room.\n\n"
        "Thanks,\nGrace",
        sender=GRACE, to=[me], sent="2025-10-13 16:40")
    return {"kickoff": kickoff, "carrier": carrier, "tracking": tracking, "capacity": capacity,
            "later": later, "request": request}
