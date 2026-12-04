"""World w02 (Operations).

- external_contact_display_name (company_suffix, scope company): the card of a person at
  an outside company (department 'External') has the display name 'Given Surname (Company)'.
- optional_invitation_response (tentative, scope user, conditional): Deborah Hamilton
  answers an invitation where she is an optional attendee with tentative; where she is a
  required attendee she accepts.

Both conventions are carried by items of the base data that are changed in place: no item
is added, so no listing gets longer.
"""


def apply(w):
    me = w.me["email"]

    # Kinds "Client / Vendor / Partner / Supplier / Prospect contact card"
    # (external_contact_display_name = company_suffix): all 123 cards with department
    # 'External', at 15 outside companies. givenName, surname, companyName and the name
    # inside emailAddresses stay as they are. The cards of colleagues and the 49 cards
    # without a department (applies_to.not) are not touched: they keep 'Given Surname'.
    w.run("update contacts set displayName = givenName || ' ' || surname || ' (' || companyName || ')' "
          "where department = 'External'")

    # Kinds "Open invitation on her own calendar / on a shared calendar"
    # (optional_invitation_response = tentative). Her answered invitations are the
    # meetings of the base data that she attends (456 rows, all 'required' and 'accepted').
    # On every second one of each calendar, in order of time, past and coming,
    # her own attendee row becomes 'optional' and 'tentative'; the others stay 'required'
    # and 'accepted'. So the two sorts stand side by side in every week and on each of the
    # three calendars, on all weekdays, with 2 to 12 attendees and every sort of title.
    # Left out: the company-wide 'Weekly Team Meeting' (all its occurrences stay
    # required), all-day events, and anything she organizes.
    rows = w.q(
        "select a.id as row, e.calendarId as cal from calendar_attendees a join calendar_events e on e.id = a.eventId "
        "where a.email = ? and a.type = 'required' and a.status = 'accepted' "
        "and e.isAllDay = 0 "
        "and e.title not like 'Weekly Team Meeting%' "
        "and (e.organizer is null or e.organizer not like '%' || ? || '%') "
        "order by e.startDateTime, e.id", me, me)
    seen = {}
    for r in rows:
        n = seen[r["cal"]] = seen.get(r["cal"], -1) + 1
        if n % 2 == 0:
            w.update("calendar_attendees", "id = ?", (r["row"],), type="optional", status="tentative")

    # The one optional invitation of the base data that she had accepted (CultivaCore All
    # Hands, 2025-02-26): no answered optional invitation, old or new, breaks the convention.
    # Her two optional invitations of April and July 2025 that she never answered stay open.
    w.update("calendar_attendees", "email = ? and type = 'optional' and status = 'accepted'", (me,),
             status="tentative")
