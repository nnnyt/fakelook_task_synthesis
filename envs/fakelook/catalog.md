# Function catalog

Written by `python3 -m synth.catalog merge` from `catalog/*.json`. Do not edit.
163 of 185 parameters are verified (writable, readable through the tools, and visible in the database).

## calendar

### schedule_meeting

Create a calendar event, alone or with attendees, once or as a series. Tools: `create_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title | list_calendar_events returns it as subject and as title |
| `startDateTime` | string |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | the text is stored as given, not normalised; with isAllDay=true on create it is replaced by midnight of the day |
| `endDateTime` | string |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime | with isAllDay=true on create it is replaced by midnight of the start day (end = start) |
| `calendarId` | string/number |  | verified | get_calendar_event: calendarId | calendar_events.calendarId | takes the id from list_calendars, not the name |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location | list_calendar_events returns it as location.displayName |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.bodyHtml | also stored in calendar_events.description; list_calendar_events returns body.content, bodyHtml, description and bodyPreview |
| `attendees` | array of mail addresses |  | verified | get_calendar_event: attendees.emailAddress.address | calendar_attendees.email | an address is not checked against the users; the name stored is the address, not the display name; the organizer is always added as an attendee with status accepted |
| `isAllDay` | boolean | false | verified | get_calendar_event: isAllDay | calendar_events.isAllDay | the times of day are lost: start and end both become midnight of the start day |
| `isInPersonMeeting` | boolean | false | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored and read as the opposite, isOnlineMeeting; onlineMeetingUrl and onlineMeetingProvider stay null |
| `importance` | string | "normal" | verified | get_calendar_event: importance | calendar_events.importance |  |
| `showAs` | string | "busy" | verified | get_calendar_event: showAs | calendar_events.showAs | cancel_calendar_event sets it to 'free' |
| `reminderMinutesBeforeStart` | number | 15 | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes |  |
| `responseRequested` | boolean | false | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | only list_calendar_events returns it; the tool's default (0) is the opposite of the company's events (1 in 818 of 825) |
| `allowForwarding` | boolean | false | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding |  |
| `categories` | array of category names |  | verified | get_calendar_event: categories | calendar_events.categories | only the 56 names of get_calendar_categories are accepted: Alert, All-Company, Analytics, Announcement, Approval, Automated, Business Services, Client, Company, Confluence, Consulting, Conversion, Corporate, Customer, Decision, Digest, Employee, Engagement, Experiments, External, Feature Adoption, Health, Healthcare, HR, Industry, Insights, Internal, IT, Journey, KPIs, Manufacturing, Metrics, Newsletter, Notification, Partner, Performance, Product, Production, Project, Prospect, Report, Request, Retail, Retention, Rollout, Sales, Security, Status, Supplier, System, Technology, Testing, Update, Usage, User Analytics, Vendor. Stored as JSON text in the event row; the tables event_categories, calendar_categories and categories stay empty |
| `isRecurring` | boolean | false | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | list_calendar_events returns a series as one item for each occurrence, with id '<id>_<date>', seriesMasterId=<id> and isRecurring=false |
| `recurrenceType` | string | "daily" | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern | monthly is stored and read as absoluteMonthly, yearly as absoluteYearly; used only when the same call gives isRecurring=true |
| `recurrenceInterval` | integer | 1 | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern | used only when the same call gives isRecurring=true |
| `recurrenceDaysOfWeek` | array of weekday names |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern | weekly only |
| `recurrenceEndDate` | string |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range | used only when the same call gives isRecurring=true |

- calendar_events.organizer is written as JSON {"name", "address"} of the logged-in user; no tool sets another organizer. The company's events have null there in 770 of 825
- each attendee has a type (required/optional) in calendar_attendees.type, returned as attendees.type; no tool sets it, the tool always writes required
- get_calendar_event returns sensitivity, onlineMeetingUrl, onlineMeetingProvider, seriesMasterId, createdDateTime, lastModifiedDateTime; list_calendar_events also allowNewTimeProposals, hideAttendees, isOrganizer, recurrenceId, changeKey, bodyPreview: no write tool sets them
- list_calendar_events returned isOrganizer=true for event 375, whose organizer is cameron.bryant

### change_meeting

Change an existing calendar event: its time, place, text, attendees, options, calendar or recurrence. Tools: `update_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: id | calendar_events.id |  |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title | list_calendar_events returns it as subject and as title |
| `startDateTime` | string |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | the text is stored as given, not normalised; with isAllDay=true on create it is replaced by midnight of the day |
| `endDateTime` | string |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime | with isAllDay=true on create it is replaced by midnight of the start day (end = start) |
| `calendarId` | string/number |  | verified | get_calendar_event: calendarId | calendar_events.calendarId |  |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location | list_calendar_events returns it as location.displayName; an empty string does not clear it |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.bodyHtml | also stored in calendar_events.description; list_calendar_events returns body.content, bodyHtml, description and bodyPreview |
| `attendees` | array of mail addresses |  | verified | get_calendar_event: attendees.emailAddress.address | calendar_attendees.email | the new list replaces all attendee rows, also the organizer's; an update sends no invitation mail |
| `isAllDay` | boolean |  | verified | get_calendar_event: isAllDay | calendar_events.isAllDay | on update the times are kept |
| `isInPersonMeeting` | boolean |  | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored and read as the opposite, isOnlineMeeting; onlineMeetingUrl and onlineMeetingProvider stay null |
| `importance` | string |  | verified | get_calendar_event: importance | calendar_events.importance |  |
| `showAs` | string |  | verified | get_calendar_event: showAs | calendar_events.showAs | cancel_calendar_event sets it to 'free' |
| `reminderMinutesBeforeStart` | number |  | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes |  |
| `responseRequested` | boolean |  | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | only list_calendar_events returns it; the tool's default (0) is the opposite of the company's events (1 in 818 of 825) |
| `allowForwarding` | boolean |  | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding |  |
| `categories` | array of category names |  | verified | get_calendar_event: categories | calendar_events.categories | only the 56 names of get_calendar_categories are accepted: Alert, All-Company, Analytics, Announcement, Approval, Automated, Business Services, Client, Company, Confluence, Consulting, Conversion, Corporate, Customer, Decision, Digest, Employee, Engagement, Experiments, External, Feature Adoption, Health, Healthcare, HR, Industry, Insights, Internal, IT, Journey, KPIs, Manufacturing, Metrics, Newsletter, Notification, Partner, Performance, Product, Production, Project, Prospect, Report, Request, Retail, Retention, Rollout, Sales, Security, Status, Supplier, System, Technology, Testing, Update, Usage, User Analytics, Vendor. Stored as JSON text in the event row; the tables event_categories, calendar_categories and categories stay empty |
| `isRecurring` | boolean |  | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | list_calendar_events returns a series as one item for each occurrence, with id '<id>_<date>', seriesMasterId=<id> and isRecurring=false |
| `recurrenceType` | string |  | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern | monthly is stored and read as absoluteMonthly, yearly as absoluteYearly; used only when the same call gives isRecurring=true |
| `recurrenceInterval` | integer |  | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern | used only when the same call gives isRecurring=true |
| `recurrenceDaysOfWeek` | array of weekday names |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern | weekly only |
| `recurrenceEndDate` | string |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range | used only when the same call gives isRecurring=true |

- the same calendar_events row is updated; lastModifiedDateTime and changeKey are set to the time of the call
- an update with the id of one occurrence ('4_2025-10-22') inserts a new calendar_events row (seriesMasterId=4, recurrenceId=20251022, recurrenceExceptionType='single') with a copy of all attendee rows of the series; the list then shows this row instead of the occurrence

### cancel_meeting

Cancel a calendar event: it stays in the calendar, marked as cancelled. Tools: `cancel_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: isCancelled | calendar_events.title | there is no cancelled column: the event is cancelled by the prefix 'Canceled: ' of its title |
| `comment` | string |  | write-only |  |  | stored only in the application's log (calendar_event_changes.comment); no tool returns it and the cancellation mails do not contain it. Left out, the log holds 'This event has been cancelled' |
| `sendCancellation` | boolean | true | unusable |  |  | the application wrote the same mails with false as with the default; only the text of the answer differs |

- a cancelled series is still listed, each occurrence with isCancelled=true
- attendee rows are not changed

### delete_meeting

Delete a calendar event, or one occurrence of a series. Tools: `delete_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: id | calendar_events.id | the row is removed; the read tools then no longer return the event |


### respond_to_invitation

Accept, decline or tentatively accept a meeting to which the logged-in user is invited. Tools: `accept_meeting`, `decline_meeting`, `tentatively_accept_meeting`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: attendees.status.response | calendar_attendees.status | the three tools have the same parameter and differ only in the status they write (accepted, declined, tentative) |

- a declined event stays in the calendar and in the list
- calendar_attendees has the columns comment and proposedNewTime; no tool sets them

### create_calendar

Create a new calendar of the logged-in user. Tools: `create_calendar`. Read with: `list_calendars`, `get_calendar`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `name` | string |  | verified | list_calendars: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | a colour name is stored as its hex value and read as a name; a hex value that is no named colour is read as some other name ('#abcdef' as lightPink, '#00b050' as lightGreen) |

- list_calendars and get_calendar return isDefaultCalendar, canEdit, canShare, owner (get_calendar also canViewPrivateItems); no tool sets them

### change_calendar

Rename a calendar or change its colour. Tools: `update_calendar`. Read with: `list_calendars`, `get_calendar`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string/number |  | verified | get_calendar: id | calendars.id |  |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | read as a colour name, not as the hex value |


### delete_calendar

Delete a calendar with everything on it. Tools: `delete_calendar`. Read with: `list_calendars`, `get_calendar`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string/number |  | verified | list_calendars: id | calendars.id | the row is removed; the events of the calendar are deleted with it, without a warning and without mail |


### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `list_calendar_events` | a date range (startDateTime, endDateTime; default: from now for one week), calendar ids | none, and no pages; returns every event that overlaps the range, in full (with body and all attendees) | oldest first, by start; a result that is cut off at 100,000 characters keeps the start of the range and loses the later events | 4,200 chars | default (14 to 21 October): 11 events, 62,773 characters; one past week (6 to 13 October): 13 events, 64,071; one week 13 to 20 October: 18 events, 86,257; four past weeks (15 September to 13 October): 68 events, 369,321; four coming weeks: 51 events, 269,915; the year 2025: 512 events, 2,284,538 (the first 100,000 characters hold 22 events, up to 6 February); one week of calendar 5 alone: 16 events, 50,218 | recurrenceType, recurrenceInterval, recurrenceDaysOfWeek, recurrenceEndDate | no text search: the meetings of one kind are found only by listing weeks, and about one week fits into one result. One item is 1,300 to 5,600 characters (median 3,500); an occurrence of the weekly meeting with 73 attendees is 21,000. Without calendarIds it returns the events of the default calendar 'Calendar' and, from the other calendars, only those the logged-in user attends; with calendarIds (the ids as strings, ["4","5"]) every event of those calendars. A name in calendarIds (["Team Calendar"]) did not filter: 13 events came back for a week in which calendar 4 has 3; ["999"] returned 'No calendar events found.'. Events that end exactly at the start of the range or start exactly at its end are included. A series is returned as one item per occurrence (id '<id>_<date>', seriesMasterId, isRecurring=false) without its recurrence rule; an event with isRecurring=1 and no rule is returned once. Cancelled events are returned, with isCancelled=true |
| `get_calendar_event` | only an id (an event id, or '<id>_<date>' for one occurrence of a series) | one event | one item | 3,000 chars | event 400 (7 attendees): 3,043 characters; event 826 (1 attendee): 1,567; event 1 (25 attendees): 7,759; occurrence '4_2025-10-29' (73 attendees): 20,020 | responseRequested | returns any event by its id, also one on another calendar that the logged-in user does not attend; the only tool that returns the recurrence rule (recurrence.pattern, recurrence.range) |
| `list_calendars` | nothing: it returns all calendars | none | by id, oldest first | 210 chars | 5 calendars, 1,044 characters | - | the colour is returned as a name (lightBlue), not as the stored hex value |
| `get_calendar` | only an id | one calendar | one item | 230 chars | calendar 4: 229 characters; calendar 7: 269 | - | takes the id, not the name; 999 -> TOOL ERROR ItemNotFound |

### What the account can reach

Can: read, change, cancel and delete every event on the calendars Calendar (her default), Team Calendar and Work Calendar, also events organized by others (events 375, 374 and 362 were changed, cancelled and deleted); create events on Calendar, Team Calendar, Work Calendar and on calendars she creates; rename and recolour every calendar, also the system calendar Birthdays; delete Team Calendar, Work Calendar, United States holidays and her own calendars (calendar 6, her own, was deleted; the three others have isRemovable=1 and were not tried); respond to events where she has an attendee row and is not the organizer.

Cannot: create events on Birthdays and United States holidays (canEdit=0): READ_ONLY_CALENDAR; delete the calendars Calendar and Birthdays (isRemovable=0): 'Cannot delete the default calendar'; see, in list_calendar_events without calendarIds, the events of Team Calendar and Work Calendar that she does not attend (31 of 61 in the four weeks before 13 October); they come back when calendarIds names the calendar; the calendars of other users: the database has one set of five calendars, not one per user; Birthdays and United States holidays hold no events.

### How items are stored

| item | tables | recipe | the tools show it when |
| --- | --- | --- | --- |
| calendar event | calendar_events, calendar_attendees, recurrence_rules | `w.calendar.add_event` | get_calendar_event: always, by its id. list_calendar_events without calendarIds: its time overlaps the range, and it is on the default calendar 'Calendar' or the logged-in user has an attendee row; with calendarIds: it is on one of those calendars |
| calendar | calendars | `w.calendar.add_calendar` | always: list_calendars returns every calendar |

### What the application writes by itself

- `calendar_event_changes` (any): the application's change log of events; a row is written on every create, update, cancel and delete, and the rows of an event are deleted with the event or its calendar
- `calendar_changes` (any): the application's change log of calendars; written on create and update, deleted with the calendar

### Unexpected behaviour

- The read tools changed nothing in the database: list_calendar_events, get_calendar_event, list_calendars, get_calendar and get_calendar_categories were each called with --diff and showed no change.
- create_calendar_event with isAllDay=true, start 09:05 and end 09:50 stored start = end = '2025-10-17T00:00:00.000Z'. Every later update_calendar_event of that event without new times, even of the subject alone, failed with 'End time must be after start time'.
- update_calendar_event with only a new start later than the stored end failed with 'End time must be after start time'; nothing was stored.
- create_calendar_event stores the times as the text it gets: '2025-10-22 13:00' became '2025-10-22 13:00Z', '2025-10-22T16:00:00+02:00' stayed as it was.
- create_calendar_event without isInPersonMeeting stored isOnlineMeeting=1; 747 of the company's 825 events have 0.
- create_calendar_event without responseRequested stored 0; 818 of the company's 825 events have 1.
- create_calendar_event stored the attendee's address as her name (name='mark.clark@cultivacore.com'); the company's events hold display names. It accepted 'nobody@nowhere.example' and 'MARK.CLARK@cultivacore.com' (stored in capitals; the invitation still reached Mark Clark's Inbox).
- update_calendar_event with attendees replaced all attendee rows: the organizer's own row was deleted when she was not in the new list. It wrote no invitation mail.
- update_calendar_event with location '' did not clear the location.
- update_calendar_event with recurrenceType and recurrenceEndDate but without isRecurring changed nothing on a recurring event (828): the rule stayed daily.
- update_calendar_event with isRecurring=true on event 645 (which starts on 16 October) wrote the rule with range.startDate '2025-10-14', the application's date; on event 826, where the same call also gave a new start, startDate was the day of the new start.
- update_calendar_event on '4_2025-10-22', one occurrence of a series, inserted a new event row 830 with a copy of the 73 attendee rows; delete_calendar_event on '4_2025-11-05' added the date to recurrence_rules.exceptions; tentatively_accept_meeting on '4_2025-10-29' changed the user's response for the whole series.
- The logged-in user could update, cancel and delete events that others organized (375, 374, 362).
- cancel_calendar_event does not delete: it puts 'Canceled: ' before the title and sets showAs to 'free'. isCancelled in the read tools is true for such an event; the table has no column for it.
- cancel_calendar_event with sendCancellation=false answered 'Cancellation not sent to attendees' and wrote the same mails as without it. The cancellation mails have the subject 'Canceled: Canceled: <title>' and are stored with the attendee as sender and the logged-in user as recipient, in the attendee's Inbox. The comment is in none of them.
- delete_calendar_event wrote no mail to the attendees and removed the event's log rows.
- delete_calendar on a calendar with an event deleted the event too. On Birthdays (not the default calendar) it answered 'Cannot delete the default calendar'.
- update_calendar renamed the system calendar Birthdays (canEdit=0) without an error.
- A calendar colour is stored as hex and read as a name: '#abcdef' was read back as 'lightPink'.
- list_calendar_events without calendarIds left out the events of Team Calendar and Work Calendar that the logged-in user does not attend (for example the Monday series 'Team Standup - CultivaCore', event 1); with calendarIds ["5"] they were returned.
- list_calendar_events returns the occurrences of a series with isRecurring=false and without the rule; 59 of the company's 61 events with isRecurring=1 have no rule and are returned once, with isRecurring=true.
- The baseline stores the location as JSON text ({"displayName": "Skype"}) and the tools write plain text ('PROBE-calendar-loc-02'); get_calendar_event returned the plain name for both.

## contacts

### add_contact

Add a contact card to the logged-in user's contacts. Tools: `create_contact`. Read with: `get_contact`, `list_contacts`, `search_people`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | get_contact: displayName | contacts.displayName | required by create_contact; an empty string is rejected (BadRequest: displayName is required). Not unique: a second 'Karen Robinson' was accepted |
| `givenName` | string |  | verified | get_contact: givenName | contacts.givenName | not derived from displayName: stays NULL when not given (search_people then shows givenName = displayName) |
| `surname` | string |  | verified | get_contact: surname | contacts.surname |  |
| `emailAddresses` | array of {address, name?} |  | verified | get_contact: emailAddresses | contacts.emailAddresses | a JSON list in one text column; update replaces the whole list. An address without '@' is rejected (InvalidArgument: Invalid email address). An unknown key in an entry ('type') is dropped. The same address may be on several contacts |
| `businessPhones` | array of string |  | verified | get_contact: businessPhones | contacts.businessPhones | a JSON list in one text column; update replaces the whole list |
| `mobilePhone` | string |  | verified | get_contact: mobilePhone | contacts.mobilePhone | no format check |
| `companyName` | string |  | verified | get_contact: companyName | contacts.companyName | list_contacts search also matches this column |
| `department` | string |  | verified | get_contact: department | contacts.department |  |
| `officeLocation` | string |  | verified | get_contact: officeLocation | contacts.officeLocation |  |
| `jobTitle` | string |  | verified | get_contact: jobTitle | contacts.jobTitle |  |
| `personalNotes` | string |  | verified | get_contact: personalNotes | contacts.personalNotes | list_contacts search does not match this column; search_people does not return it |
| `businessAddress` | object {street, city, state, postalCode, countryOrRegion} |  | verified | get_contact: businessAddress | contacts.businessAddress | a JSON object in one text column; read the parts as businessAddress.street, .city, .state, .postalCode, .countryOrRegion. Only the parts given are stored; update replaces the whole object, it does not merge. An unknown part ('bogus') is dropped |
| `homeAddress` | object {street, city, state, postalCode, countryOrRegion} |  | verified | get_contact: homeAddress | contacts.homeAddress | as businessAddress |
| `otherAddress` | object {street, city, state, postalCode, countryOrRegion} |  | verified | get_contact: otherAddress | contacts.otherAddress | as businessAddress |

- the call writes one row to contacts and nothing else: createdBy = 24 (the logged-in user), createdDateTime = lastModifiedDateTime = the time of the call with milliseconds ('2025-10-14T00:00:24.560Z'); no row in user_contacts
- get_contact also returns middleName, homePhones, birthday and categories; no write tool sets them (a call with these keys succeeded and stored nothing). The base contacts have categories (['Internal','Employee'] on 123, ['External', <industry>, <relation>] on 123) and homePhones on 123; middleName and birthday are NULL on all
- createdBy is in no tool result: the tools do not show whether a contact is a company contact (createdBy NULL) or the user's own
- user_contacts.isFavorite exists, but no tool sets or returns it (a row with isFavorite=1 changed nothing in get_contact)
- the tables contact_lists and contact_list_members are empty and no tool reads or writes them

### edit_contact

Change fields of an existing contact card. Tools: `update_contact`. Read with: `get_contact`, `list_contacts`, `search_people`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `contactId` | string or number |  | unusable |  |  | selects the contact; it is not stored. The number and the same number as a string both work. An id that does not exist, the id of another user's private contact, and the id of a company contact the user has deleted all give ItemNotFound |
| `displayName` | string |  | verified | get_contact: displayName | contacts.displayName | required by create_contact; an empty string is rejected (BadRequest: displayName is required). Not unique: a second 'Karen Robinson' was accepted |
| `givenName` | string |  | verified | get_contact: givenName | contacts.givenName | not derived from displayName: stays NULL when not given (search_people then shows givenName = displayName) |
| `surname` | string |  | verified | get_contact: surname | contacts.surname |  |
| `emailAddresses` | array of {address, name?} |  | verified | get_contact: emailAddresses | contacts.emailAddresses | a JSON list in one text column; update replaces the whole list. An address without '@' is rejected (InvalidArgument: Invalid email address). An unknown key in an entry ('type') is dropped. The same address may be on several contacts |
| `businessPhones` | array of string |  | verified | get_contact: businessPhones | contacts.businessPhones | a JSON list in one text column; update replaces the whole list |
| `mobilePhone` | string |  | verified | get_contact: mobilePhone | contacts.mobilePhone | no format check |
| `companyName` | string |  | verified | get_contact: companyName | contacts.companyName | list_contacts search also matches this column |
| `department` | string |  | verified | get_contact: department | contacts.department |  |
| `officeLocation` | string |  | verified | get_contact: officeLocation | contacts.officeLocation |  |
| `jobTitle` | string |  | verified | get_contact: jobTitle | contacts.jobTitle |  |
| `personalNotes` | string |  | verified | get_contact: personalNotes | contacts.personalNotes | list_contacts search does not match this column; search_people does not return it |
| `businessAddress` | object {street, city, state, postalCode, countryOrRegion} |  | verified | get_contact: businessAddress | contacts.businessAddress | a JSON object in one text column; read the parts as businessAddress.street, .city, .state, .postalCode, .countryOrRegion. Only the parts given are stored; update replaces the whole object, it does not merge. An unknown part ('bogus') is dropped |
| `homeAddress` | object {street, city, state, postalCode, countryOrRegion} |  | verified | get_contact: homeAddress | contacts.homeAddress | as businessAddress |
| `otherAddress` | object {street, city, state, postalCode, countryOrRegion} |  | verified | get_contact: otherAddress | contacts.otherAddress | as businessAddress |

- only the given columns change, and lastModifiedDateTime is set to the time of the call
- a company contact (createdBy NULL) is changed in place, for every user: updating contact 5 (Karen Robinson) changed the shared row, and createdBy stayed NULL

### remove_contact

Remove a contact from the logged-in user's contacts. Tools: `delete_contact`. Read with: `get_contact`, `list_contacts`, `search_people`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `contactId` | string or number |  | unusable |  |  | selects the contact; it is not stored. The number and the same number as a string both work. An id that does not exist, the id of another user's private contact, and the id of a company contact the user has deleted all give ItemNotFound |

- a grader must look for two results: a deleted contacts row (the user's own contact) or an inserted user_contacts row with isHidden=1 (a company contact)

### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `get_contact` | only a contact id | one contact | one item | 1,190 chars | a base contact: 1,192 characters; a contact with only a name: 670 characters | - | returns every column of contacts but createdBy. The id comes from list_contacts or search_people |
| `list_contacts` | nothing (all contacts), a text query (search) that matches part of the display name, a mail address or the company name, without regard to case | count: default 50, at most 250; no pages, so contacts after the first `count` cannot be reached except with a narrower search | by display name, A to Z; a result that is limited or cut off keeps the start of the alphabet | 1,200 chars | no arguments: 50 contacts, 58,825 characters; count=200: 200 contacts, 241,800 characters; count=250: all 248 contacts, 299,478 characters (an agent sees about the first 83); search='cultivacore': 50 contacts, 64,338 characters; search='cultivacore', count=250: 73 contacts, 94,045 characters; search='PROBE': 2 contacts, 2,019 characters; count=3: 3,338 characters | - | every contact comes in full, as in get_contact. The search does not match jobTitle, department or personalNotes ('PROBE-Title', 'PROBE-Dept', 'PROBE-notes' found nothing, 'No contacts found.'). The limit of 50 also applies to a search. To read the contacts of one company an agent searches the company name: search='Enterprise Software Co' gave 15 contacts, 17,564 characters |
| `search_people` | a text query that matches part of a name or a mail address; an empty query matches everybody | limit: default 10, at most 1000; no pages | users of the company first, by relevance to the logged-in user (relevanceScore 6, then 4, then 1) and by name; then contacts that are not users, by contact id. A result that is limited or cut off keeps the most relevant users | 515 chars | query='a': 10 people, 6,016 characters; query='a', limit=1000: 248 people, 127,745 characters; query='karen': 1 person, 657 characters; query='PROBE': 1 person, 528 characters | businessPhones, mobilePhone, officeLocation, personalNotes, businessAddress, homeAddress, otherAddress | it mixes two tables: the company's users (from users, with scoredEmailAddresses) and the contacts whose mail address is no user's. 'id' is a user id for the first and a contact id for the second, and the two overlap (124 was both System Bot and the contact Timothy Black), so an id from here is not safe for get_contact. A person who is a user is shown from the users table: after update_contact set contact 5's jobTitle to 'PROBE-Title-05', search_people still showed 'Staff Engineer'. It returns displayName, givenName, surname, emailAddresses (address, name, rank), companyName, jobTitle, department. It does not match jobTitle ('Engineer' found nobody) |

### What the account can reach

Can: all 246 company contacts (createdBy NULL): 123 with department External at 15 outside companies (Enterprise Software Co, Digital Marketing Agency, Strategic Consulting Group, Professional Services LLC, Tech Innovations LLC, Healthcare Solutions, Financial Services Group, Creative Design Studio, ...) and 123 with the categories Internal, Employee; the contacts she creates herself (createdBy 24); the base database has none.

Cannot: a private contact of another user (createdBy = another user id): list_contacts and search_people do not show it and get_contact answers ItemNotFound; the base database has none; a company contact that she has deleted (user_contacts row with isHidden=1); the base database has no such row for her.

### How items are stored

| item | tables | recipe | the tools show it when |
| --- | --- | --- | --- |
| contact | contacts, user_contacts | `w.contacts.add_contact` | contacts.createdBy is NULL (a company contact) or the logged-in user's id, and user_contacts has no row (logged-in user, contact) with isHidden=1. user_contacts rows of other users and rows with isHidden=0 change nothing. A second recipe, hide_contact, writes the isHidden row that delete_contact leaves for a company contact |

### Unexpected behaviour

- delete_contact on a company contact (createdBy NULL) does not delete it: it inserted user_contacts(userId=24, contactId=7, isFavorite=0, isHidden=1) and left the contacts row. After that list_contacts, get_contact, update_contact and delete_contact treat contact 7 as not existing for her (ItemNotFound), while search_people still shows Aria Hamilton, because she is also a user. delete_contact on her own contact (248) deleted the row
- update_contact on a company contact changes the one shared row for all users (contact 5: jobTitle 'Staff Engineer' -> 'PROBE-Title-05')
- update_contact replaces a list or an address as a whole: businessAddress {city:'OnlyCity4'} on a contact with a full address left only the city; emailAddresses [] removed all addresses
- update_contact with an empty string stores '' and not NULL (companyName, mobilePhone); get_contact then returns ""
- update_contact with only contactId fails: 'Forbidden: No update data provided'
- create_contact does not look for duplicates: a second contact 'Karen Robinson' with karen.robinson@cultivacore.com was created next to the company contact (id 249 beside id 5)
- create_contact with displayName '' fails ('BadRequest: displayName is required'); with the address 'not-an-email' it fails ('InvalidArgument: Invalid email address'); nothing is stored in either case
- create_contact stores nothing for keys the schema does not have (middleName, categories, birthday, homePhones; 'bogus' inside an address; 'type' inside an email entry) and still answers 'Contact created successfully'
- create_contact and update_contact answer with four lines only (ID, Name, Email, Company); the stored card is seen with get_contact
- no read tool changed the database: list_contacts, get_contact and search_people with --diff all printed 'DB changes: none'
- the 246 base contacts all have createdDateTime = lastModifiedDateTime = '2025-10-14T00:00:00Z', so the base data shows no history in time; contacts made by the tools have times with milliseconds
- on an instance built with the recipes: a contact with createdBy = another user (Karen Robinson) was in no tool result; a company contact that is not a user (Rahul Lewis), hidden with a user_contacts isHidden=1 row, was gone from list_contacts and from search_people
- search_people returned 248 people for 'a' with 247 different ids: user ids and contact ids are one number space in its result (id 124 twice, System Bot and Timothy Black)

## drive

### upload_file

Put a new file into a folder of a team drive. Tools: `upload_drive_item`. Read with: `get_drive_item`, `list_drive_items`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `driveId` | string/number |  | verified | get_drive_item: webUrl | drive_items.driveId | no read tool returns driveId as a field of its own: it is the driveId the agent asked with, and part of webUrl |
| `parentId` | string/number |  | verified | get_drive_item: parentId | drive_items.parentId | 'root' is accepted and stored as the id of the root folder. list_drive_items does not return parentId, but it lists by folder |
| `fileName` | string |  | verified | get_drive_item: name | drive_items.name | must be unique in the folder, also against deleted items |
| `content` | string (base64) |  | write-only |  | drive_items.content | no tool of the environment returns the content of a drive file; a read tool shows only its length in bytes as size. A grader can decode drive_items.content (base64); a solving agent cannot read what existing files say |
| `contentType` | string | "application/octet-stream" | verified | get_drive_item: mimeType | drive_items.mimeType |  |

- the application also stores createdByUserId='24' and createdByDisplayName='Deborah Hamilton' (the logged-in user); get_drive_item returns the name as createdBy and as lastModifiedBy. No tool sets them. In the base database 1,426 of 1,673 items have no author (get_drive_item then leaves out createdBy and lastModifiedBy); 197 are by Deborah Hamilton (drives Product and All Company) and 50 files by Lucas Wilson (Product/General, 2025-09-12 to 2025-10-13)
- createdDateTime and lastModifiedDateTime are set to the time of the call, with milliseconds (2025-10-14T00:00:48.355Z); the base items have none (2025-06-28T06:34:50Z). No tool sets them; both read tools return them
- size is the number of bytes of the decoded content (19 for 19 bytes); in the base database size is not the length of the content (24 of 1,456 files agree)
- the columns storageId and filePath stay empty, in the upload and in every base item; file_storage (42 rows) belongs to mail attachments
- the parent folder's lastModifiedDateTime does not change when a file is put into it

### create_folder

Make a new folder in a team drive. Tools: `create_folder`. Read with: `get_drive_item`, `list_drive_items`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `driveId` | string/number |  | verified | get_drive_item: webUrl | drive_items.driveId | returned only inside webUrl |
| `parentId` | string/number |  | verified | get_drive_item: parentId | drive_items.parentId |  |
| `name` | string |  | verified | get_drive_item: name | drive_items.name | must be unique in the parent folder, also against deleted items |

- author and times are stored as for a file: createdByUserId '24', createdByDisplayName 'Deborah Hamilton', both times the time of the call; mimeType stays empty and get_drive_item leaves the field out
- in the base database 66 folders have a lastModifiedDateTime before their createdDateTime, and no folder has the two equal

### rename_or_move_item

Rename a file or folder, move it to another folder of the same drive, or both. Tools: `update_drive_item`. Read with: `get_drive_item`, `list_drive_items`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `driveId` | string/number |  | unusable |  |  | it only says where the item is; no call changed drive_items.driveId, and a newParentId in another drive is refused, so an item cannot leave its drive |
| `itemId` | string/number |  | unusable |  |  | it only names the item to change; it is not a stored value |
| `name` | string |  | verified | get_drive_item: name | drive_items.name | the extension and mimeType are not checked against each other; mimeType stays |
| `newParentId` | string/number |  | verified | get_drive_item: parentId | drive_items.parentId | 'root' is accepted. Together with name it renames and moves in one call |

- lastModifiedDateTime becomes the time of the call; createdBy stays, and lastModifiedBy stays the creator too: after Deborah renamed a file of Lucas Wilson, get_drive_item still returned lastModifiedBy 'Lucas Wilson'. Who renamed or moved an item is stored nowhere
- the old name and the old folder are not kept anywhere: a grader sees a move only as the new parentId against the baseline

### delete_item

Delete a file or a folder with everything in it (soft delete). Tools: `delete_drive_item`. Read with: `get_drive_item`, `list_drive_items`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `driveId` | string/number |  | unusable |  |  | it only says where the item is |
| `itemId` | string/number |  | unusable |  |  | it only names the item to delete; the deletion is stored in drive_items.deletedDateTime, which no read tool returns (a deleted item is only missing) |

- the row stays in drive_items with deletedDateTime set; name, parentId and lastModifiedDateTime do not change. No base item is deleted (deletedDateTime is empty in all 1,673)
- no tool restores a deleted item or lists deleted items

### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `list_drive_items` | a drive id and a folder id (one folder per call; without folderId the root) | top (declared default 50, max 250) and skip; without top all 74 items of the largest folder came back, so the default of 50 is not applied. 'count' is the number of items in this result, not the total in the folder | folders first, then files, each by name with capital letters before small ones (Team_... before business_...); top keeps the start of that order, skip moves on | 250 chars | root of Product: 5 items, 1,031 characters; Product/General: 74 items, 18,334 characters; top 5: 1,055 characters; top 20: 4,896 characters; top 20 skip 70: the last 4 items, 1,055 characters; Product/planning with probes: 22 items, 5,716 characters | parentId, createdBy, lastModifiedBy, webUrl, content | no search and no listing across folders: to see a whole drive an agent must call it once for every folder (Product: 44 folders, 268 items; All Company: 43 folders, 305 items; about 70,000 characters each in all). The largest folder has 74 items, so no single result comes near 100,000 characters. An empty folder, and the id of a file, give the text 'No items found in this folder.' |
| `get_drive_item` | a drive id and an item id | one item | one item | 370 chars | a file with an author: 372 characters; a base file without author: 296; a folder: 244 to 347 | content | the only tool that shows the author (createdBy, lastModifiedBy; both are createdByDisplayName, left out when the item has none) and parentId. It never returns the content of a file. The root folder is returned by its number (7 for Product) but not by 'root' (error 'Invalid ID format: root') |

### What the account can reach

Can: the drive of the team Product (drive id 2, root folder 7; she is owner of the team): folders General, planning, projects, ship-it, System Announcements; the drive of the team All Company (drive id 9, root folder 40; she is member): folders General, Announcements, wins, random, System Announcements; in both she can read, upload, make folders, rename, move and delete any item, also those of other people.

Cannot: the drives of the teams Engineering (1), Sales (3), Marketing (4), Operations (5), HR (6), Finance (7) and Customer Service (8): list_drives leaves them out, and every read and write tool answers 'Folder not found' or 'Item not found' for them; the content of any file, in any drive: no tool returns it; deleted items.

### How items are stored

| item | tables | recipe | the tools show it when |
| --- | --- | --- | --- |
| drive file | drive_items | `w.drive.add_file` | the logged-in user is a member of the team that owns the drive (Product, All Company) and deletedDateTime is empty; list_drive_items shows it in the folder that parentId names |
| drive folder | drive_items | `w.drive.add_folder` | the logged-in user is a member of the team that owns the drive (Product, All Company) and deletedDateTime is empty |

### Unexpected behaviour

- all nine drives are named 'Documents', and list_drives returns only id, name and driveType: the two drives the account sees cannot be told apart by list_drives. The team shows only in the folders below the root (planning, projects, ship-it in drive 2 = Product; wins, random, Announcements in drive 9 = All Company)
- no tool returns the content of a file. upload_drive_item stores the content in drive_items.content, but an agent can never read a file back, its own or an existing one
- most refusals come back as an ordinary result, not as a tool error: 'Folder not found. Verify the drive ID and item ID are correct.' (parentId 999999, a parent in another drive, a drive closed to the account), 'Item not found...' (itemId or newParentId that does not exist, a deleted item), 'An item with this name already exists in the folder.', 'At least one of 'name' or 'newParentId' must be provided.' None of them changes the database
- upload_drive_item with a parentId that does not exist answers 'Upload not found. Verify the drive ID and item ID are correct.' and stores nothing
- tool errors (also without a change): a file as parent in create_folder or as newParentId ('InvalidRequest: Parent item is not a folder'), a folder moved into its own subfolder ('Cannot move a folder into its own child'), get_drive_item with itemId 'root' ('Invalid ID format: root')
- upload_drive_item on a name that the folder already has does not replace the file: it answers 'An item with this name already exists in the folder.' There is no tool that changes the content of an existing file
- a deleted item keeps its name in the unique index (driveId, parentId, name): after deleting PROBE-drive-02-renamed.csv from the root, an upload of the same name there failed with the tool error 'InternalServerError: UNIQUE constraint failed: drive_items.driveId, drive_items.parentId, drive_items.name'
- delete_drive_item on a folder sets deletedDateTime on the folder and on everything below it, with one time (deleted folder 1675: rows 1674, 1675, 1676, 1678 got the same deletedDateTime). The message says only 'Item 1675 deleted successfully.'
- update_drive_item sets lastModifiedDateTime, but lastModifiedBy stays the creator: Deborah renamed Lucas Wilson's screenshot_356150.png and get_drive_item returned lastModifiedBy 'Lucas Wilson' afterwards
- upload_drive_item does not check the content: 'this is not base64 !!' was stored as 'thisisnotbase64=' with size 11; any contentType text is stored ('PROBE/weird')
- list_drive_items without top returned all 74 items of Product/General although the tool declares a default of 50
- an item is found only under its own drive: get_drive_item(driveId 2, itemId 2) answers 'Item not found' for an item of drive 1, and a newParentId in drive 9 is refused for an item of drive 2
- one base item has a createdDateTime after the application's date (2026-01-12T10:00:07Z, by Deborah Hamilton)

## mail

### send_mail

Send a new mail, or save it as a draft. Tools: `send_email`. Read with: `view_email`, `list_emails`, `search_emails`, `get_conversation_messages`, `get_email_mime`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `to` | array of mail addresses |  | verified | view_email: toRecipients | messages.toRecipients | the application stores the address without the name ({"emailAddress":{"address":...}}); each recipient who is a user with a mailbox gets an email_folders row in her Inbox, unread |
| `subject` | string |  | verified | view_email: subject | messages.subject |  |
| `body` | string |  | verified | view_email: body | messages.body_content | always stored as body_contentType='text', also when it has tags; bodyPreview is the text without tags, whitespace collapsed, 255 characters |
| `cc` | array of mail addresses |  | verified | view_email: ccRecipients | messages.ccRecipients | list_emails, search_emails and get_conversation_messages do not return cc: only view_email and get_email_mime do |
| `bcc` | array of mail addresses |  | verified | view_email: bccRecipients | messages.bccRecipients | only view_email returns it |
| `saveAsDraft` | boolean | false | verified | search_emails: isDraft | messages.isDraft |  |
| `importance` | string | "normal" | verified | view_email: importance | messages.importance |  |

- view_email also returns categories (messages.categories, a JSON list of names); 838 mails have some (Product 337, System 160, Update 125, Alert 117), but no tool sets the categories of a mail
- the read tools return conversationId; a new mail gets conversationId = its own id
- the mail's own times cannot be set: sentDateTime and receivedDateTime are the application's clock (2025-10-14T00:00 plus the time the instance has run)
- no tool changes a mail or a draft after it was made (only attachments can be added to a draft)

### send_saved_draft

Send a draft that exists. Tools: `send_draft`. Read with: `view_email`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | id of a draft |  | verified | search_emails: isDraft | messages.isDraft | a mail that is not a draft: 'BadRequest: The message is not a draft.' |

- the message keeps its id and its attachments

### reply_to_mail

Reply to a mail, to the sender or to all, at once or as a draft. Tools: `reply_to_email`, `create_reply_draft`, `create_reply_all_draft`. Read with: `view_email`, `list_emails`, `search_emails`, `get_conversation_messages`, `get_email_mime`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | id of a mail |  | verified | view_email: conversationId | messages.conversationId | an id that does not exist: 'ItemNotFound: The specified message was not found.'; the original mail is not changed (not marked read) |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `cc` | array of mail addresses |  | verified | view_email: ccRecipients | messages.ccRecipients | reply all does not copy anybody to cc by itself: all recipients of the original go to `to` |
| `bcc` | array of mail addresses |  | verified | view_email: bccRecipients | messages.bccRecipients |  |
| `replyAll` | boolean | false | verified | view_email: toRecipients | messages.toRecipients | only reply_to_email has it; create_reply_all_draft is the same as replyAll=true saved as a draft, create_reply_draft the same as false |

- a reply takes the names of the recipients from the original mail, so toRecipients has name and address; cc and bcc given to the tool have the address only
- importance cannot be set on a reply: it is 'normal'

### forward_mail

Forward a mail to other people, at once or as a draft. Tools: `forward_email`, `create_forward_draft`. Read with: `view_email`, `list_emails`, `search_emails`, `get_conversation_messages`, `get_email_mime`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | id of a mail |  | verified | view_email: conversationId | messages.conversationId | an id that does not exist: 'ItemNotFound' |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `toRecipients` | array of mail addresses |  | verified | view_email: toRecipients | messages.toRecipients |  |
| `cc` | array of mail addresses |  | unusable |  |  | only create_forward_draft declares it, and it does not store it; forward_email has no cc |
| `bcc` | array of mail addresses |  | unusable |  |  | only create_forward_draft declares it, and it does not store it; forward_email has no bcc |


### attach_file

Add a file to a draft. Tools: `add_email_attachment`. Read with: `list_email_attachments`, `get_email_attachment`, `get_email_mime`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | id of a draft |  | verified | view_email: hasAttachments | attachments.sourceId | a mail that is not a draft (6862): 'InternalServerError' |
| `name` | string |  | verified | list_email_attachments: name | attachments.name |  |
| `textContent` | string |  | verified | get_email_attachment: contentBytes | attachments.contentHash | the content is in a file of the container (attachments.filePath), not in the database; the database has its size and its sha256 |
| `htmlContent` | string |  | verified | get_email_mime: the part with the file name | attachments.contentHash | as textContent |
| `contentBytes` | base64 string |  | verified | get_email_attachment: contentBytes | attachments.contentHash | as textContent |
| `contentType` | string |  | verified | list_email_attachments: contentType | attachments.contentType |  |
| `isInline` | boolean | false | verified | list_email_attachments: isInline | attachments.isInline |  |

- list_email_attachments also returns contentId (always null) and lastModifiedDateTime; no tool sets them
- no tool removes an attachment

### mark_read

Mark mails read or unread. Tools: `mark_email_read`. Read with: `list_emails`, `view_email`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of mail ids |  | verified | list_emails: id | email_folders.emailId |  |
| `isRead` | boolean |  | verified | view_email: isRead | email_folders.isRead | the read mark is per user and folder (email_folders.isRead); messages.isRead is another column, which get_conversation_messages returns |


### flag_mail

Flag a mail for follow-up, mark the flag complete, or remove it. Tools: `flag_email`. Read with: `view_email`, `list_emails`, `search_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of mail ids |  | verified | list_emails: id | messages.id |  |
| `flagStatus` | string |  | verified | view_email: flag.flagStatus | messages.flagStatus | the flag is on the message row, which all users share: it is not per user |


### file_mail

Move mails to another folder: a custom folder, the Archive, or Deleted Items. Tools: `move_email`, `archive_email`, `delete_email`. Read with: `search_emails`, `list_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of mail ids |  | verified | search_emails: id | email_folders.emailId | a mail in Drafts: 'Cannot move from Drafts to Archive. Allowed destinations: Deleted Items'; an id that does not exist is reported as failed |
| `destinationFolder` | string: a system folder word, the display name or the id of a folder |  | verified | search_emails: folderId | email_folders.folderId | only move_email has it; archive_email moves to Archive (175) and delete_email to Deleted Items (172). A name that does not exist: 'InvalidDestination: Destination folder ... not found'. 'sent' as destination answers OK and changes nothing |


### copy_mail

Put a copy of a mail into another folder. Tools: `copy_email`. Read with: `search_emails`, `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of mail ids |  | verified | list_emails: id | messages.id | an id that does not exist is reported as failed (ItemNotFound) |
| `destinationId` | string: a system folder word, the display name or the id of a folder |  | verified | list_emails: folder | email_folders.folderId | the description lists only system folders, but a custom folder name works |


### make_folder

Create a custom mail folder. Tools: `create_mail_folder`. Read with: `list_mail_folders`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | list_mail_folders: displayName | folders.displayName | a second folder with the same name is made without an error |
| `parentFolderId` | id of a folder |  | write-only |  | folders.parentFolderId | list_mail_folders lists a child folder like any other and does not say what its parent is. An id that does not exist: 'BadRequest: Parent folder not found' |

- no tool renames or deletes a folder

### manage_categories

Create, change or delete a category of the master list. Tools: `create_email_category`, `update_email_category`, `delete_email_category`. Read with: `list_email_categories`, `get_email_category`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | get_email_category: displayName | categories.displayName | a name that exists: 'Conflict: A category with this name already exists' |
| `color` | string |  | verified | get_email_category: color | categories.color | stored as a hex colour: preset0 #FF0000, preset7 #FF1493, preset9 #0000FF |
| `categoryId` | number |  | verified | list_email_categories: id | categories.id | an id that does not exist: 'ItemNotFound: The specified category was not found.' |

- no tool gives a category to a mail, so the master list and the categories on the mails are not connected through the tools
- the categories table has no user column: the list is one for all users

### task_from_mail

Make a to-do task from a mail. Tools: `create_task_from_email`. Read with: .

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `emailId` | id of a mail |  | write-only |  | task_linked_resources.externalId | no tool of the mail area shows the task or its link to the mail; the tools of the todo area were not called. An id that does not exist: 'ItemNotFound'. A second call for the same mail returns the same task and writes nothing |


### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `view_email` | only a message id | one mail | one item | 1,700 chars | a mail with one recipient: 1,728 characters; a reply-all with the quoted original: 2,359; a mail to four people: 1,809 | - | the only tool besides get_email_mime that returns ccRecipients and bccRecipients; it returns any mail by id, also one that is not in the logged-in user's mailbox (6584) and one with a future date (3104); markAsRead=true sets the read mark |
| `list_emails` | a folder: inbox, sent, drafts, deleted, junk, archive, outbox, or the display name or id of a custom folder | limit 10 by default, 100 at most; offset for pages | newest first by receivedDateTime; a limited or cut result keeps the newest | 1,050 chars | inbox, limit 10: 10 mails, 10,210 characters; limit 100: 100 mails back to 2025-10-10, 106,967 characters; limit 100 offset 500: 100 mails from 2025-08/09 with many recipients, 307,517 characters; sent, limit 3: 2,882 | cc, bcc, body (only bodyPreview), sentDateTime, isDraft, folderId | no filter by text, sender or date; mails with a time after the application's clock are not listed; 100 mails can exceed the 100,000 characters an agent sees, so pages of 50 are safer |
| `search_emails` | a text query (subject and body), a folder, a sender address, a to address, a cc address, a date range, read status, has attachments | limit 50 by default, 100 at most (400 asked: 100 returned); no offset | newest first; a limited result keeps the newest, the older mails cannot be reached except with a narrower date range | 1,050 chars | query 'NOTI-18': 4 mails, 3,203 characters; query 'dashboard' limit 25: 27,430; limit 100: 100 mails, 105,033; dateFrom 2025-10-06 dateTo 2025-10-13 limit 100: 100 mails that reach back only to 2025-10-11, 99,981 characters; from+folder+unread: 1 mail, 1,237 | cc, bcc, body (only bodyPreview), categories | returns folderId and isDraft, which list_emails does not. Without a folder it searches every folder, also Drafts and custom folders. dateTo includes that day. Future mail is not found. The to and cc filters do not find mails written through the tools (see behaviours). A query with the name of an attachment found nothing |
| `get_conversation_messages` | only a conversation id (list_emails, search_emails and view_email return it) | limit 10 by default; offset for pages; limit 100 returned all 18 | oldest first; a limited result keeps the oldest | 1,500 chars | a conversation of 3 mails: 3,244 characters; of 18 mails (limit 100): 26,954; limit 3 offset 2: 4,772 | cc, bcc, conversationId of each mail, isDraft | returns the full body of every mail and parentFolderId (messages.parentFolderId, mostly null). isRead here is messages.isRead, not the user's read mark. It returns only the mails that the logged-in user has in a folder: a conversation of other people is empty. 'total' repeats the count of the page |
| `get_email_mime` | only a message id | one mail | one item | 1,200 chars | a mail with three small attachments: 1,227 characters | flag, categories, isRead, conversationId | plain text with From, To, Cc, Subject, Date, Importance and every attachment in base64: a large attachment makes it large |
| `list_email_attachments` | only a message id | none | by attachment id, oldest first | 210 chars | a mail with 3 attachments: 631 characters | the content | returns id, name, contentType, size, isInline, contentId, lastModifiedDateTime |
| `get_email_attachment` | a message id, with an attachment id or a part of its name | one attachment | one item | 185 chars | a 13 byte file: 183 characters with the content in base64; includeContent=false: 133; a message with 3 attachments and no choice: a list of the names, 295 characters | - | the content is base64, so a file of 75,000 bytes fills the 100,000 characters |
| `list_mail_folders` | nothing: it lists all folders of the logged-in user | none | by folder id: the 7 system folders, then custom folders as created | 107 chars | 7 folders: 746 characters; 10 folders: about 1,070 | parentFolderId | totalItemCount counts conversations with a time before the clock, not mails (Inbox: 520 for 1,219 mails), and is computed at the call, not read from folders.totalItemCount |
| `list_email_categories` | nothing: it lists all categories | none | categories of the master list first (by id), then the names used on mails with negative ids, by name | 79 chars | 56 names: 4,404 characters; 58: 4,566 | - | the entries with negative ids are not rows of the categories table |
| `get_email_category` | only a category id | one category | one item | 69 chars | one category: 69 characters | - |  |

### What the account can reach

Can: her own folders: Inbox (1,219 mails before today), Sent Items (485), Drafts (empty), Deleted Items (2), Junk Email (empty), Outbox (empty), Archive (16), and the custom folders she creates; search_emails without a folder also returns the mails that have an email_folders row of user 24 in folders that are not hers: the shared folders Inbox (id 1) and Sent Items (id 2) without owner, and Inbox (519) and Sent Items (520) of Matthew Kelly; list_emails does not reach these; view_email takes any message id, also a mail of other people that is in none of her folders (6584).

Cannot: list or search the mailbox of another user: list_emails, search_emails and get_conversation_messages return only mails with an email_folders row of user 24; mails with a time after the application's clock (87 in her Inbox, up to 2026-03-31): list_emails and search_emails hide them; view_email by id shows them; the folders of other users: list_mail_folders returns only hers.

### How items are stored

| item | tables | recipe | the tools show it when |
| --- | --- | --- | --- |
| mail | messages, email_folders, attachments | `w.mail.add_mail` | user 24 has an email_folders row for it (she is the sender, a recipient, or the recipe got folder=...) and its receivedDateTime is before the application's clock (2025-10-14T00:00Z at start); a draft needs isDraft=1 and a row in her Drafts |
| mail attachment | attachments | `w.mail.add_mail` | attachments.source='email' and sourceId = the id of the mail; get_email_attachment returns attachments.content (base64) when the row has it |
| mail folder | folders | `w.mail.add_folder` | folders.userId = 24 |
| mail category | categories | `w.mail.add_category` | always: the list has no owner |
| to-do task | todo_tasks, task_linked_resources, todo_task_lists | none: a task belongs to the todo area, whose recipes write it; a task made from a mail differs only by one task_linked_resources row (applicationName='Microsoft Outlook', displayName = the subject, externalId = the message id as text, resourceType='message') | not probed through the todo tools |

### What the application writes by itself

- `folders` (update: totalItemCount, unreadItemCount): counters that the application computes again for every folder a write touches (the first write after start changes them a lot: Inbox 111 -> 520)
- `messages` (update: changeKey, lastModifiedDateTime, isRead, odata_etag): stamps the application writes when a mail is read or marked; messages.isRead is not the user's read mark and is also set on other mails of the conversation
- `email_folders` (update: isRead): view_email with markAsRead=true sets the read mark while reading; a grader that checks the read mark must read email_folders.isRead itself
- `todo_task_lists` (insert): the default list 'Tasks' is made on the first use of create_task_from_email

### Unexpected behaviour

- send_email stores recipients as {"emailAddress":{"address":...}} without name and without spaces; search_emails with to=logan.foster@cultivacore.com folder=sent then returned only the old mail 4416 and none of the five probe mails sent to him, and cc=donna.ford@... / cc=logan.foster@... returned nothing although three probe mails had them in cc. A mail seeded with the spelling of the base data ('"address": "..."') is found by the cc and to filters. So a grader must read cc in the database, and an agent cannot find its own sent mails by recipient
- send_email to nobody.probe@cultivacore.com and probe@external-example.org answered 'Email sent successfully': the mail is stored in Sent Items, no address is checked
- send_email stores a body with HTML tags as body_contentType='text'; replies and forwards are 'html' and hold the quoted original after the new text
- create_forward_draft accepts cc and bcc and stores neither
- add_email_attachment on a sent mail fails with 'InternalServerError', not with a reason
- move_email from Inbox to 'junk' worked although the description allows only 'deleted' and 'archive'; move_email to 'sent' answered 'moved' and changed nothing; from Drafts only Deleted Items is allowed
- delete_email on a mail in Deleted Items deletes the messages row, which is shared: the mail is gone for every user
- copy_email makes a new message with a new id in the same conversation, and the copy is read although the original was unread
- flag_email and move_email write to the shared messages row (flagStatus, parentFolderId), so a flag set by one user is the flag for all
- mark_email_read (and view_email with markAsRead) on a mail also set messages.isRead=1 on another mail of the same conversation
- view_email returned mail 6584, which is in no folder of the logged-in user, and mail 3104, which has a future date: it reads any message id (the write tools were not tried on such mails)
- list_mail_folders reported Inbox totalItemCount 520 while folders.totalItemCount was 111 and the Inbox had 1,219 mails before today: it counts conversations at the time of the call
- create_mail_folder made a second folder with the same name 'PROBE-mail-17' without an error; move_email by name then went to the first one
- create_task_from_email flags the mail, and its first use creates the default to-do list 'Tasks'
- the application's clock starts at 2025-10-14T00:00:00Z when the instance starts and then runs: mails sent through the tools have times a few minutes after midnight, later than every visible past mail, so they are first in every list
- the mailbox of the logged-in user has 87 Inbox mails and 25 Sent mails dated after 2025-10-14 (up to 2026-03-31); the list and search tools hide them
- get_conversation_messages reports 'total' equal to the size of the page (3 for limit 3 in a conversation of 18)
- a seeded attachment row without content (name only) is answered by get_email_attachment with a generated placeholder file

## teams

### create_channel

Open a new channel in a team the user belongs to. Tools: `create_channel`. Read with: `list_team_channels`, `get_channel`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | list_team_channels: the channel is listed under the team that was asked for (no teamId field is returned) | channels.teamId | only the teams of the account work: 2 Product and 9 All Company. teamId=1 (Engineering) and teamId=999 both answer OK with the text 'Access denied. You may not have permission to create channels in this team.' and write nothing |
| `displayName` | string (1-50 characters) |  | verified | get_channel: displayName | channels.displayName | a name that the team already has is rejected: 'planning' in team 2 gave TOOL ERROR 'Conflict: A channel with this name already exists in the team' |
| `description` | string |  | verified | get_channel: description | channels.description | the stored default '<name> channel' is in no existing channel: a channel made by the tool without a description differs from every seeded one |
| `membershipType` | string | "standard" | verified | get_channel: membershipType | channels.membershipType | list_team_channels does not return it. A private channel got no member rows (user_channels stayed empty) and the account read and posted in it as in any other |

- channels.webUrl is written by the application ('https://teams.microsoft.com/l/channel/<teamId>/<channelId>'); get_channel returns it
- get_channel returns isFavoriteByDefault and createdDateTime; no tool sets them. channels.moderationMode ('anyone') and layout ('posts') are stored and no tool returns or sets them
- no tool renames or deletes a channel, and no tool changes a team or its members

### post_channel_message

Post a message in a channel, or reply to a message of that channel (replyToId). Tools: `send_channel_message`. Read with: `get_channel_messages`, `get_channel_message`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | get_channel_messages: the message is listed under the team and channel that were asked for (no teamId field is returned) | channel_messages.teamId | must be the team of the channel: teamId=9 with channelId=7 gave TOOL ERROR 'BadRequest: Team ID does not match the channel's team'. A team the account is not in (teamId=1) gave TOOL ERROR 'Forbidden: Access denied to this channel' |
| `channelId` | string/number |  | verified | get_channel_messages: the message is listed under the channel that was asked for (no channelId field is returned) | channel_messages.channelId | channelId=9999 gave TOOL ERROR 'ItemNotFound: Channel not found' |
| `message` | string |  | verified | get_channel_message: body.content | channel_messages.bodyContent | stored as plain text as given: HTML tags are kept as characters, and '@Gabriel Lopez' in the text writes no row to message_mentions (get_channel_message returns mentions=[]). get_channel_messages returns only the first 100 characters as 'preview' |
| `subject` | string |  | verified | get_channel_message: subject | channel_messages.subject | a reply may carry a subject too (PROBE-teams-15) |
| `replyToId` | string/number |  | verified | get_channel_messages: replyToId | channel_messages.replyToId | the id must be a message of the same channel that is not deleted: 999999, 16180 (a message of channel 7, sent to channel 47) and a deleted message all gave TOOL ERROR 'InternalServerError: Failed to create message' and wrote nothing. A reply to a reply is stored with the reply's id (no flattening to the first message) |

- the sender is always the logged-in user (fromUserId 24, fromDisplayName, fromEmail); the time is the application's clock
- the application writes etag = the id as text and webUrl = 'https://teams.microsoft.com/l/message/<teamId>/<channelId>/<id>'; the seeded messages have NULL in both
- get_channel_message returns importance (always 'normal' from the tool; 67 seeded messages have 'high'), attachments [{id, name, contentType}] and mentions [{mentionText, mentioned}]; no tool sets them. Reactions (message_reactions, 4,486 rows) are returned by no tool
- get_channel_message returns lastModifiedDateTime = createdDateTime while the column is NULL

### edit_channel_message

Replace the text of a channel message that the user sent. Tools: `update_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | unusable |  |  | selects the message; nothing of it is stored |
| `channelId` | string/number |  | unusable |  |  | selects the message; it must be the channel of the message. A message cannot be moved to another channel |
| `messageId` | string/number |  | unusable |  |  | selects the message; only the user's own, not deleted messages can be edited |
| `content` | string (at least 1 character) |  | verified | get_channel_message: body.content | channel_messages.bodyContent |  |
| `contentType` | string | "text" | verified | get_channel_message: body.contentType | channel_messages.bodyContentType | send_channel_message has no such parameter and always stores 'text'; html can only be reached by an edit. get_channel_messages does not return it |

- an edit shows only as lastModifiedDateTime later than createdDateTime (get_channel_message); subject and replyToId cannot be changed

### delete_channel_message

Delete a channel message that the user sent. Tools: `delete_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | unusable |  |  | selects the message; nothing of it is stored |
| `channelId` | string/number |  | unusable |  |  | selects the message; nothing of it is stored |
| `messageId` | string/number |  | unusable |  |  | selects the message. The delete is a mark in channel_messages.deletedDateTime: a grader reads it there; through the tools the message is gone |

- a reply to a deleted message stays listed with its replyToId (21641 after 21640 was deleted)
- no seeded message is deleted (deletedDateTime NULL in all 21,637)

### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `list_team_channels` | a team id | none; every channel of the team | by name (capital letters first: General, System Announcements, planning, ...) | 90 chars | team 2: 5 channels, 438 characters; team 9 with one new channel: 6 channels, 546 characters | membershipType, createdDateTime, webUrl | returns id, displayName, description. A team the account is not in: TOOL ERROR 'Forbidden' |
| `get_channel` | a team id and a channel id | one channel | one item | 270 chars | channel 7: 278 characters; channel 47: 266 characters | - | returns id, displayName, description, membershipType, webUrl, isFavoriteByDefault, createdDateTime; no message count and no members |
| `get_channel_messages` | a team id and a channel id; nothing else: no text query, no date range, no sender | limit, default 20, at most 50 (80 and 5000 gave an input validation error); no offset and no pages: only the newest 50 messages of a channel can be listed | newest first by createdDateTime; first-level messages and replies mixed in one flat list; the older messages are the ones lost | 267 chars | channel 7 planning, default: 20 messages, 5,354 characters, back to 2025-10-13 12:00. Channel 6 General, limit 50: 50 messages, 13,347 characters. Channel 37 System Announcements: all 7 messages, 2,044 characters. The 50 newest reach back to: Product General 2025-10-10, planning 2025-10-09, projects 2025-10-09, ship-it 2025-10-10; All Company General 2025-09-19, random 2025-05-27, Announcements 2025-02-18, wins 2024-10-28 (55 messages); both System Announcements channels are listed whole (7 and 17 messages) | message (only the first 100 characters, as preview, then '...'), contentType, lastModifiedDateTime (whether a message was edited), importance, mentions, attachments | returns id, replyToId, subject, preview, createdDateTime, from (a display name). Messages with a time after the application's clock are left out (the seed has messages up to 2026; 61 of channel 7 are later than 2025-10-14 00:00), and so are deleted ones. A convention that shows in channel messages can be learned only from the newest 50 of a channel: in the four busy Product channels that is four days of chatter |
| `get_channel_message` | a team id, a channel id and a message id | one message | one item | 440 chars | message 16180: 440 characters; with three mentions: 696 characters; with one attachment: 651 characters | - | returns id, replyToId, subject, body.contentType, body.content (whole), createdDateTime, lastModifiedDateTime, from, importance, attachments, mentions; not the replies to the message and not reactions. It also returns a message whose time is after the clock (16162, 2025-10-14 07:25), which the list hides. With the wrong channel id: OK with the text 'Message not found...' |
| `search_chat_messages` | a text query over chat messages and chat topics (chats only: 'PROBE-teams', the text of my channel messages, found nothing) | limit, default 20, at most 50; offset; returns totalCount and hasMore | newest first; pages reach everything | 364 chars | 'onboarding': totalCount 213, 20 results, 7,271 characters | - | the only text search of the area. Returns messageId, chatId, chatTopic ('Direct Message' for a one-on-one chat), content (the whole text), from, createdDateTime, hasAttachments, mentions (a number) |
| `get_chat_messages` | a chat id | limit, default 20, at most 50; offset; returns totalCount and hasMore | newest first; pages reach everything | 280 chars | chat 364: 20 messages, 5,760 characters; limit 50 offset 50: 50 messages, 13,900 characters, back to 2025-10-01; totalCount 838 | - | returns id, subject, preview (150 characters were returned uncut), createdDateTime, from. totalCount counts also the messages after the clock, which are not listed. A chat without the account: OK with the text 'Access denied to chat 1...' |
| `list_user_chats` | nothing: all chats of the logged-in user | limit, default 20, at most 50; offset; hasMore | by last activity, newest first | 340 chars | default: 20 chats, 6,903 characters; limit 50 offset 20: the other 24 chats, 8,088 characters | members (the other person of a one-on-one chat shows only when she wrote the last message) | 44 chats: 10 group chats with a topic and 34 one-on-one chats, all with the topic 'Direct Message'. totalCount is the number of chats on the page, not of all |
| `get_chat_details` | a chat id | one chat | one item | 1,050 chars | group chat 364 with 5 members: 1,050 characters | - | returns topic, chatType, webUrl, created and updated times, members (id = user id, displayName, email, roles), memberCount, unreadCount |

### What the account can reach

Can: the teams Product (id 2; Deborah Hamilton is its owner; 12 members with the System Bot) and All Company (id 9; member; 75 members): read their channels and messages, post, reply, create channels; Product channels: General (6), planning (7), projects (8), ship-it (9), System Announcements (37); All Company channels: General (32), Announcements (33), wins (34), random (35), System Announcements (44); edit and delete only her own channel messages; the 44 chats she is a member of, read only: group chats Product Team Sync (363), Design & Discovery (364), Launch & GTM (365), Metrics & Bets (366), Sprint Coordination (713), Epic Alignment (714), Post-Ship Review (715), Stakeholder Mgmt (716), document collaboration (727), file coordination (728), and 34 one-on-one chats.

Cannot: the teams Engineering (1), Sales (3), Marketing (4), Operations (5), HR (6), Finance (7), Customer Service (8): list_teams does not list them; get_team, get_channel_messages, get_channel_message and send_channel_message answer 'Forbidden: Access denied', create_channel answers 'Access denied'; messages of other people: no edit, no delete; chats she is not a member of (about 330 of the 374 chats); writing into a chat, starting a chat, reacting, mentioning, pinning, attaching a file, renaming or deleting a channel, changing team members: no tool; channel messages older than the newest 50 of a channel, unless their id is known.

### How items are stored

| item | tables | recipe | the tools show it when |
| --- | --- | --- | --- |
| channel | channels, drive_items | `w.teams.add_channel` | the logged-in user is a member of the channel's team (team_members): Product or All Company |
| channel message | channel_messages, followed_threads, message_mentions | `w.teams.add_channel_message` | the logged-in user is a member of the team, deletedDateTime is NULL, and for get_channel_messages: createdDateTime is not after the application's clock and the message is among the 50 newest such messages of its channel. get_channel_message shows any message of her teams that is not deleted, by id |
| chat message | chat_messages, chats, chat_members | `w.teams.add_chat_message` | the logged-in user is a member of the chat (chat_members) and createdDateTime is not after the application's clock |

### Unexpected behaviour

- The application's clock starts near 2025-10-14T00:00:00Z when the instance starts and then runs: my writes were stamped 00:01 to 00:04. get_channel_messages, get_chat_messages and search_chat_messages hide every message with a later time. The seed has such messages (channel messages up to 2026-03, 61 in Product/planning after 2025-10-14 00:00); a recipe message at 2025-10-14 02:00 was not listed either.
- get_channel_messages has no offset: with limit 50 (the maximum) the 51st newest message of a channel cannot be listed by any tool, and no tool searches channel messages (search_chat_messages searches chats only).
- Several refusals come back as OK, not as a tool error: create_channel in a team the account is not in ('Access denied...'), update/delete of another person's message ('Access denied. You can only edit your own messages.'), a message id that does not exist or is deleted ('Message not found...'), a chat of other people. Nothing is written in these cases.
- create_channel without a description stores '<displayName> channel', not NULL as in the seeded channels.
- create_channel with membershipType 'private' or 'shared' stores the type and nothing else: no member rows, and the channel reads and posts like a standard one.
- send_channel_message with replyToId of a message that does not exist, is deleted, or is in another channel fails with 'InternalServerError: Failed to create message'.
- A reply to a reply keeps the reply's id in replyToId; threads are not flattened. get_channel_message does not list the replies of a message; a thread is put together from replyToId in the list.
- '@Name' in the text of send_channel_message makes no mention: message_mentions gets no row and get_channel_message returns mentions=[]. Seeded messages have mention rows, and the tool returns those.
- update_channel_message without contentType sets bodyContentType back to 'text', also on a message that was 'html'.
- delete_channel_message only sets deletedDateTime; the row stays. Replies to the deleted message stay listed.
- list_team_members returns the id of the membership row as 'id'; get_chat_details returns the user id as 'id' of a member.
- get_chat_messages reports a totalCount that includes messages hidden by the clock (chat 364: totalCount 838, of which 36 are later than 2025-10-14 00:00).

## todo

### make_list

Create a new, empty to-do list. Tools: `create_todo_list`. Read with: `list_todo_lists`, `get_todo_list`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | list_todo_lists: displayName | todo_task_lists.displayName |  |

- the list is stored with userId = the logged-in user, isOwner=1, isShared=0 and wellknownListName null (read as 'none'); no tool sets isShared, isOwner or wellknownListName

### rename_list

Give a to-do list another name. Tools: `update_todo_list`. Read with: `list_todo_lists`, `get_todo_list`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `listId` | string/number |  | verified | list_todo_lists: id | todo_task_lists.id | selects the list |
| `displayName` | string |  | verified | list_todo_lists: displayName | todo_task_lists.displayName |  |

- lastModifiedDateTime of a list is stored but no tool returns it

### delete_list

Delete a to-do list with everything in it. Tools: `delete_todo_list`. Read with: `list_todo_lists`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `listId` | string/number |  | verified | list_todo_lists: id | todo_task_lists.id | selects the list |


### add_task

Put a task on a to-do list, with due time, reminder, importance, recurrence and categories. Tools: `create_todo_task`. Read with: `get_todo_task`, `list_todo_tasks`, `get_todo_list`, `list_todo_smart_list_tasks`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `listId` | string/number |  | verified | list_todo_tasks: listId | todo_tasks.listId | a task result does not carry the list id as a field: the list is known from the listId of the call that returned it (and from '@odata.context' in get_todo_task). A string '2' works like the number |
| `title` | string |  | verified | get_todo_task: title | todo_tasks.title |  |
| `body` | string |  | verified | get_todo_task: body.content | todo_tasks.body | bodyContentType is always 'text'; the body field is left out when there is none |
| `importance` | integer |  | verified | get_todo_task: importance | todo_tasks.importance | 0 is read as 'normal', 1 as 'high' |
| `status` | integer |  | verified | get_todo_task: status | todo_tasks.status | 0 is read as 'notStarted', 1 as 'completed' |
| `dueDateTime` | string |  | verified | get_todo_task: dueDateTime.dateTime | todo_tasks.dueDateTime | the string is not checked or normalised; without a due time the field is null |
| `reminderDateTime` | string |  | verified | get_todo_task: reminderDateTime.dateTime | todo_tasks.reminderDateTime | sets isReminderOn; the string is not checked |
| `recurrence` | string |  | verified | get_todo_task: recurrence | todo_tasks.recurrence | stored as a JSON string holding an RRULE and returned as the RRULE, not as the word: daily='RRULE:FREQ=DAILY', weekdays='RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR', weekly='RRULE:FREQ=WEEKLY', monthly='RRULE:FREQ=MONTHLY', yearly='RRULE:FREQ=YEARLY'. It is only a label: completing a recurring task made no next task |
| `categories` | array |  | verified | get_todo_task: categories | todo_tasks.categories | stored as a JSON array in one text column. Only the six colour names and 'myDay:YYYY-MM-DD' are accepted; any other name fails the whole call with 'InternalServerError'. The field is left out of a result when the column is null |

- createdDateTime and lastModifiedDateTime are set by the application and returned by get_todo_task and list_todo_tasks; no tool sets them
- completedDateTime is set by the application when status becomes 1; a task created with status=1 gets the time of creation
- task_linked_resources (a link from a task to a mail) exists as a table, is empty, and no todo tool writes or returns it

### change_task

Change a task: complete or reopen it, retitle it, set due time, reminder, importance, recurrence or categories. Tools: `update_todo_task`. Read with: `get_todo_task`, `list_todo_tasks`, `get_todo_list`, `list_todo_smart_list_tasks`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `listId` | string/number |  | unusable |  |  | only says where the task is: it must be the list that holds the task (the default list when left out). No tool moves a task to another list |
| `taskId` | string/number |  | verified | get_todo_task: id | todo_tasks.id | selects the task |
| `title` | string |  | verified | get_todo_task: title | todo_tasks.title |  |
| `body` | string |  | verified | get_todo_task: body.content | todo_tasks.body | body.contentType is always 'text' |
| `importance` | integer |  | verified | get_todo_task: importance | todo_tasks.importance | 0 is read as 'normal', 1 as 'high' |
| `status` | integer |  | verified | get_todo_task: status | todo_tasks.status | 0 is read as 'notStarted', 1 as 'completed'. The application sets and clears completedDateTime itself |
| `dueDateTime` | string |  | verified | get_todo_task: dueDateTime.dateTime | todo_tasks.dueDateTime | the string is stored as given |
| `reminderDateTime` | string |  | verified | get_todo_task: reminderDateTime.dateTime | todo_tasks.reminderDateTime | the description says 'set to null to clear', but null is rejected: a reminder cannot be removed with the tools |
| `recurrence` | string/null |  | verified | get_todo_task: recurrence | todo_tasks.recurrence | stored as a JSON string holding an RRULE and returned as the RRULE, not as the word: daily='RRULE:FREQ=DAILY', weekdays='RRULE:FREQ=WEEKLY;BYDAY=MO,TU,WE,TH,FR', weekly='RRULE:FREQ=WEEKLY', monthly='RRULE:FREQ=MONTHLY', yearly='RRULE:FREQ=YEARLY'. It is only a label: completing a recurring task made no next task |
| `categories` | array |  | verified | get_todo_task: categories | todo_tasks.categories | stored as a JSON array in one text column. Only the six colour names and 'myDay:YYYY-MM-DD' are accepted; any other name fails the whole call with 'InternalServerError'. The field is left out of a result when the column is null. The list replaces the old one |

- every successful update sets lastModifiedDateTime
- a task cannot be moved to another list

### delete_task

Delete a task and its steps. Tools: `delete_todo_task`. Read with: `get_todo_task`, `list_todo_tasks`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `listId` | string/number |  | unusable |  |  | only says where the task is; it must be the list that holds the task (the default list when left out) |
| `taskId` | string/number |  | verified | get_todo_task: id | todo_tasks.id | selects the task |


### add_step

Add a step (checklist item) to a task. Tools: `create_todo_step`. Read with: `list_todo_steps`, `get_todo_step`, `get_todo_task`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `listId` | string/number |  | unusable |  |  | only says where the task is; it must be the list that holds the task (the default list when left out) |
| `taskId` | string/number |  | verified | get_todo_task: checklistItems | todo_task_steps.taskId | a step result does not carry the task id as a field; get_todo_step shows it only inside '@odata.context' |
| `displayName` | string |  | verified | list_todo_steps: displayName | todo_task_steps.displayName |  |
| `isChecked` | boolean | false | verified | list_todo_steps: isChecked | todo_task_steps.isChecked |  |

- the application numbers the steps of a task in displayOrder (0, 1, ...); no tool sets or returns it, and the tools list steps in that order
- adding a step does not change the task's lastModifiedDateTime

### change_step

Rename a step or tick it off. Tools: `update_todo_step`. Read with: `list_todo_steps`, `get_todo_step`, `get_todo_task`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `stepId` | string/number |  | verified | get_todo_step: id | todo_task_steps.id | selects the step; no list or task id is needed |
| `displayName` | string |  | verified | get_todo_step: displayName | todo_task_steps.displayName |  |
| `isChecked` | boolean |  | verified | get_todo_step: isChecked | todo_task_steps.isChecked |  |

- the diff of checking a step showed only the step row: the task row was not touched

### delete_step

Remove a step from a task. Tools: `delete_todo_step`. Read with: `list_todo_steps`, `get_todo_step`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `stepId` | string/number |  | verified | get_todo_step: id | todo_task_steps.id | selects the step |


### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `list_todo_lists` | nothing: it returns all lists of the logged-in user | limit (default 50) and offset; limit=200 returned 63 lists | oldest list first (by id); a limited result keeps the oldest lists | 185 chars | 63 lists: default limit 50 lists, 9,223 characters; limit 200: 63 lists, 11,592 characters | - | gives id, displayName, isOwner, isShared, wellknownListName; no task counts (get_todo_counts has them) and no dates. hasMore is true whenever the page is full, also when nothing follows |
| `get_todo_list` | a list id | none; returns every task of the list in short form (includeCompleted=false leaves the completed ones out) | newest task first (createdDateTime); a result that is cut off loses the oldest tasks | 250 chars | a list of 250 tasks: 62,330 characters, all 250 tasks; a list of 3 tasks: 498 to 727 characters | body, reminderDateTime, recurrence, categories, completedDateTime, createdDateTime, checklistItems (steps) | the cheapest way to see a whole list: id, title, dueDateTime, importance, status of each task. At 250 characters a task, about 400 tasks would fit in 100,000 characters (computed, not tried) |
| `list_todo_tasks` | a list id (the default list when left out), status, importance | limit (default 50, at most 200) and offset; sortBy createdDateTime, dueDateTime, importance or title; sortDirection | newest first (createdDateTime desc) by default; a limited or cut-off result keeps the newest and loses the oldest tasks | 600 chars | list of 250 tasks: default 50 tasks, 29,522 characters; limit 200: 200 tasks, 120,817 characters, of which the first 100,000 hold 166 tasks | checklistItems (steps) | one list per call and no text search: a task is found by reading its list. Fields that are empty are left out (body, reminderDateTime, recurrence, categories, completedDateTime). Ask for at most 150 tasks per call to stay under 100,000 characters |
| `get_todo_task` | a task id together with the id of its list (the default list when left out) | one task | one item; its steps in the order they were added | 1,000 chars | a task with every field and 2 steps: 1,191 characters; a bare task: 382 characters | - | the only task read that returns the steps (checklistItems). The task id alone is not enough: with a wrong or missing list id it answers 'task was not found' |
| `list_todo_smart_list_tasks` | a smart list: myday, important, planned, tasks or flagged | limit (default 50, at most 500) and offset; orderby such as 'title asc' | newest first (createdDateTime desc); planned puts the tasks in the groups earlier, today, tomorrow, next5days, later after the limit is applied; a limited or cut-off result loses the oldest tasks | 650 chars | 251 tasks with a due time: planned with default limit 50 tasks, 34,022 characters; planned limit 500: 251 tasks, 173,140 characters, of which the first 100,000 hold 146; important limit 500: 50 tasks, 30,324 characters | checklistItems (steps), the list a task is in | the only read across all lists of the user, completed tasks included. important: importance=1. planned: any due time. myday: due on 2025-10-14 or with the category 'myDay:2025-10-14' (a myDay of another date is not shown). tasks: the default list. flagged: tasks of a list with wellknownListName 'flaggedEmails', which no tool can make. A task result does not say which list it is in, so the list id needed by get_todo_task or update_todo_task is not known from here |
| `list_todo_steps` | a task id together with the id of its list (the default list when left out) | none; all steps of the task | in the order they were added (displayOrder) | 190 chars | a task with 2 steps: 418 characters | - | returns id, displayName, isChecked, createdDateTime |
| `get_todo_step` | a step id alone | one step | one item | 275 chars | one step: 275 characters | - | its '@odata.context' names the list id and the task id of the step |

### What the account can reach

Can: every to-do list whose userId is Deborah Hamilton (24), with its tasks and steps. In the base database she has none: the default list 'Tasks' appears on first use, and everything else must be made by a world or by the agent.

Cannot: the to-do lists of any other user: a list of donna.ford@cultivacore.com was not in list_todo_lists, list_todo_tasks and get_todo_task answered 'The specified task list was not found', and its important, due-today tasks were in no smart list; the same with isShared=1 on her list; there is no tool to share a list or to assign a task to somebody.

### How items are stored

| item | tables | recipe | the tools show it when |
| --- | --- | --- | --- |
| to-do list | todo_task_lists | `w.todo.add_list` | its userId is the logged-in user; another user's list is not reachable with any tool, shared or not |
| to-do task | todo_tasks | `w.todo.add_task` | its list belongs to the logged-in user. list_todo_tasks and get_todo_task need the id of that list unless it is the default list 'Tasks'; the smart lists show it from any of her lists when it is important, has a due time, or is due or marked for 2025-10-14 |
| to-do step | todo_task_steps | `w.todo.add_step` | its task is in a list of the logged-in user; get_todo_task returns it under checklistItems |

### What the application writes by itself

- `todo_task_lists` (insert): the default list 'Tasks' (wellknownListName 'defaultList') is made on first use: list_todo_tasks without listId inserted it, though it only reads. This rule hides every inserted list from the list of changes, also one the agent made with create_todo_list: a grader that wants a new list must ask the table for it

### Unexpected behaviour

- The base database has no to-do data at all (0 lists, 0 tasks, 0 steps, for all 124 users): list_todo_lists returned an empty list on a fresh instance.
- list_todo_tasks with no listId on a fresh instance inserted the default list 'Tasks' into todo_task_lists; list_todo_lists, get_todo_counts and list_todo_smart_list_tasks did not.
- create_todo_task and update_todo_task with a category outside the six colour names (I wrote 'PROBE-cat') failed with 'InternalServerError: Failed to create/update task' and stored nothing, also the other parameters of the same call. The categories table of the database is empty; the six names are fixed in the application.
- A task id works only together with the id of its list: get_todo_task, update_todo_task, delete_todo_task, create_todo_step and list_todo_steps on a task of list 2 without listId answered 'The specified task was not found'. Steps are different: get_todo_step, update_todo_step and delete_todo_step take the step id alone.
- update_todo_task with reminderDateTime null was rejected by input validation, although the description says null clears the reminder.
- dueDateTime and reminderDateTime are stored as given, without a check: '2025-10-14', '2025-10-15T23:30:00+02:00' and 'not a date' were all stored and returned with timeZone 'UTC'. The planned smart list put '2025-10-15T23:30:00+02:00' under tomorrow.
- recurrence is returned as an RRULE ('RRULE:FREQ=WEEKLY'), not as the word that was written. Completing a task with recurrence 'weekdays' only set status and completedDateTime: no next task was made and the due time stayed.
- Setting status=1 stores completedDateTime = the time of the call (the application's clock, 2025-10-14); setting status=0 clears it. A history of tasks completed on past days can only be written into the database.
- delete_todo_list on the default list answered 'Forbidden: Cannot delete system task lists'. update_todo_list renamed the default list (to 'PROBE-todo-13'); it stayed the default list. create_todo_list with the name 'Tasks' then made a second, ordinary list of that name: list names are not unique.
- delete_todo_list deleted the list's tasks with it, and delete_todo_task deleted the task's steps, without a warning.
- get_todo_counts counts only open tasks (status 0), while the smart lists and get_todo_list return completed tasks too: with 3 tasks on the myday smart list the count for myday was 1.
- list_todo_smart_list_tasks 'planned' returns groups (earlier, today, tomorrow, next5days, later) instead of one tasks array; its totalCount is the number of all tasks with a due time.
- pagination.hasMore is true whenever the page is full: list_todo_lists with limit 1, offset 1 on two lists said hasMore=true with nothing left.
- get_todo_list returns all tasks of a list (250 of 250) with no limit, while list_todo_tasks returns 50 by default and at most 200.
- A list written into the database with wellknownListName 'flaggedEmails' feeds the 'flagged' smart list; no todo tool can make such a list.

