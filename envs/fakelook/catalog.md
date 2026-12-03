# Fakelook function catalog

Written by `python3 -m synth.catalog merge` from `catalog/*.json`. Do not edit.
97 of 109 parameters are verified (writable, readable through the tools, and visible in the database).

## calendar

### schedule_meeting

Create a calendar event, optionally with attendees, a category, and a recurrence, in Deborah's calendar or a shared calendar. Tools: `create_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title |  |
| `startDateTime` | string |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | with isAllDay the diff stored '.000Z' form; list returns '.000Z' form for every event it expands |
| `endDateTime` | string |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime | end not after start is rejected on create ('End time must be after start time') |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location | baseline rows store location as a JSON object text; the tool stores a plain string |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.bodyHtml |  |
| `calendarId` | string |  | verified | get_calendar_event: calendarId | calendar_events.calendarId | id 999 rejected (ItemNotFound); read-only calendar 2 Birthdays rejected (READ_ONLY_CALENDAR) |
| `attendees` | array |  | verified | get_calendar_event: attendees | calendar_attendees.email | every attendee is stored type=required, status=needsAction, name=email address; type cannot be set |
| `isAllDay` | boolean | false | verified | get_calendar_event: isAllDay | calendar_events.isAllDay |  |
| `isInPersonMeeting` | boolean | false | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored inverted in column isOnlineMeeting: not giving the parameter stores isOnlineMeeting=1 (online), isInPersonMeeting=true stores 0; no onlineMeetingUrl is ever written |
| `importance` | string | "normal" | verified | get_calendar_event: importance | calendar_events.importance |  |
| `showAs` | string | "busy" | verified | get_calendar_event: showAs | calendar_events.showAs |  |
| `reminderMinutesBeforeStart` | number | 15 | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes |  |
| `responseRequested` | boolean | false | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | get_calendar_event does not return this field; only list_calendar_events does. Tool default false, stored 0, but the baseline has 1 in 818 of 825 |
| `allowForwarding` | boolean | false | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding |  |
| `categories` | array |  | verified | get_calendar_event: categories | calendar_events.categories | a name that is not in get_calendar_categories is rejected: InvalidArgument 'Category does not exist'; 56 categories exist; empty list stores '[]' |
| `isRecurring` | boolean | false | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | list_calendar_events returns each occurrence as its own item (id '827_2025-10-21', seriesMasterId=827) with isRecurring false and no recurrence field |
| `recurrenceType` | string | "daily" | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern | monthly is stored as absoluteMonthly and yearly as absoluteYearly (with dayOfMonth, month), but get returns only type and interval; ignored when isRecurring is false (no rule row written) |
| `recurrenceInterval` | integer | 1 | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern |  |
| `recurrenceDaysOfWeek` | array |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern |  |
| `recurrenceEndDate` | string |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range |  |

- calendar_attendees.type (required/optional) exists, 2115 optional vs 1715 required in the data, but no tool sets it: every created attendee is required
- calendar_events.sensitivity, hideAttendees, allowNewTimeProposals and onlineMeetingUrl/Provider have no parameter; the data has allowNewTimeProposals=1 in 812 events, the tool stores 0
- a created event is stored with isOnlineMeeting=1 unless isInPersonMeeting=true; baseline has 78 online of 825
- calendar_event_changes.userEmail is 'system' for create/update

### reschedule_or_edit_meeting

Change fields of an existing calendar event in place (time, place, attendees, flags, recurrence, calendar). Tools: `update_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string |  | unusable |  |  | id of the existing event; unknown id gives ItemNotFound |
| `calendarId` | string |  | verified | get_calendar_event: calendarId | calendar_events.calendarId | id 999 rejected (ItemNotFound). Moving to calendar 2 (read-only Birthdays) was ACCEPTED, and afterwards every update of that event was rejected (READ_ONLY_CALENDAR) |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title |  |
| `startDateTime` | string |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | update with only a new start (after the old end) is rejected: End time must be after start time |
| `endDateTime` | string |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime |  |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location | baseline rows store location as a JSON object text; the tool stores a plain string |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.bodyHtml |  |
| `attendees` | array |  | verified | get_calendar_event: attendees | calendar_attendees.email | replaces the whole list and removes Deborah's own row; sending attendees:[] not probed |
| `isAllDay` | boolean |  | verified | get_calendar_event: isAllDay | calendar_events.isAllDay |  |
| `isInPersonMeeting` | boolean |  | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored inverted in column isOnlineMeeting: not giving the parameter stores isOnlineMeeting=1 (online), isInPersonMeeting=true stores 0; no onlineMeetingUrl is ever written |
| `importance` | string |  | verified | get_calendar_event: importance | calendar_events.importance |  |
| `showAs` | string |  | verified | get_calendar_event: showAs | calendar_events.showAs |  |
| `reminderMinutesBeforeStart` | number |  | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes |  |
| `responseRequested` | boolean |  | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | get_calendar_event does not return this field; only list_calendar_events does. Tool default false, stored 0, but the baseline has 1 in 818 of 825 |
| `allowForwarding` | boolean |  | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding |  |
| `categories` | array |  | verified | get_calendar_event: categories | calendar_events.categories | a name that is not in get_calendar_categories is rejected: InvalidArgument 'Category does not exist'; 56 categories exist; empty list stores '[]' |
| `isRecurring` | boolean |  | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | list_calendar_events returns each occurrence as its own item (id '827_2025-10-21', seriesMasterId=827) with isRecurring false and no recurrence field |
| `recurrenceType` | string |  | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern | monthly is stored as absoluteMonthly and yearly as absoluteYearly (with dayOfMonth, month), but get returns only type and interval; ignored when isRecurring is false (no rule row written) |
| `recurrenceInterval` | integer |  | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern |  |
| `recurrenceDaysOfWeek` | array |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern |  |
| `recurrenceEndDate` | string |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range |  |

- diff on event 826 showed the same calendar_events row updated (~), not a new row
- recurrence rule: isRecurring true wrote a new recurrence_rules row, isRecurring false deleted it

### respond_to_invitation

Deborah answers an invitation: accept_meeting sets her attendee status to accepted, decline_meeting to declined, tentatively_accept_meeting to tentative. Each tool has only eventId. Tools: `accept_meeting`, `decline_meeting`, `tentatively_accept_meeting`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string |  | unusable |  |  | the id selects the event; the tools have no other parameter, so no convention can be set. Organizer gets ErrorCalendarOrganizerCannotRespond; a non-attendee gets ErrorCalendarInvalidAttendee |

- responding comment and proposedNewTime exist as columns of calendar_attendees but no tool sets them

### cancel_meeting

Mark a calendar event as cancelled (row kept, title prefixed 'Canceled: ') and mail the attendees. Tools: `cancel_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string |  | unusable |  |  | id of the existing event; unknown id gives ItemNotFound |
| `comment` | string |  | write-only |  | calendar_event_changes.comment | no read tool returns the comment; without it the stored comment is 'This event has been cancelled' |
| `sendCancellation` | boolean | true | unusable |  |  | false still wrote the mails; behaved the same with both values |

- cancelling an event a second time wrote the 3 mails again with subject 'Canceled: Canceled: ...' and did not stop

### delete_meeting

Remove a calendar event and its attendees from the database. Tools: `delete_calendar_event`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string |  | unusable |  |  | id only; no convention |


### create_calendar

Create a new calendar owned by Deborah. Tools: `create_calendar`. Read with: `get_calendar`, `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | a hex value not in the colour list is returned as the nearest name (#123456 -> darkBlue); an unknown name ('chartreuse') is rejected: Invalid color format |

- a created calendar is stored with canEdit=1, canShare=1, isRemovable=1, owner=deborah.hamilton@cultivacore.com

### edit_calendar

Rename or recolour a calendar. Tools: `update_calendar`. Read with: `get_calendar`, `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string |  | unusable |  |  | unknown id 999 gives ItemNotFound |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | a hex value not in the colour list is returned as the nearest name (#123456 -> darkBlue); an unknown name ('chartreuse') is rejected: Invalid color format |

- system calendars were renamed too: calendar 3 'United States holidays' -> 'PROBE-x' succeeded although canEdit is false

### delete_calendar

Delete a calendar together with its events. Tools: `delete_calendar`. Read with: `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string |  | unusable |  |  | id only; the default calendar 1 is refused (Forbidden) |


### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `list_calendar_events` | a date range (startDateTime, endDateTime), calendar ids | none, no paging; returns every item in the range in full; default range is the next 7 days from the application date | oldest start first; a recurring series is expanded into one item per occurrence (id '<master>_<date>'); a cut keeps the start of the range | 4,500 chars | 2025-09-15 to 09-22: 17 items, 73,758 characters; four weeks 09-15 to 10-13: 68 items, 369,301 characters (4x range gave 5x characters); same first week with calendarIds 1,4,5: 31 items, 115,165 characters (shared calendars add events she does not attend); no arguments (next 7 days from 2025-10-14): 11 items, 62,768 characters; calendarIds 1-5 for 2024-01-01..2026-12-31: 1007 items, 4,876,930 characters (about 4,800 per item) | recurrence.pattern and recurrence.range (list returns isRecurring false for occurrences, with seriesMasterId) | no text search; every item has the full attendee list and html body, so one week is about 65,000 characters; a month passes the 100,000 limit after roughly 20 items. Unbounded probe series were expanded to 2026-12-30 |
| `get_calendar_event` | event id only | one item | not a list | 2,500 chars | event 826 (1 attendee): 1,279 chars; event 1 (about 12 attendees, recurrence): 7,759 chars | responseRequested, isOrganizer | returns recurrence (pattern and range) which list does not; body is an object for a new event, a string for others |
| `list_calendars` | nothing; returns all calendars | none | by id | 200 chars | 5 calendars, 1,044 characters | - | returns name, colour name, canEdit, canShare, owner |
| `get_calendar` | calendar id only | one item | not a list | 259 chars | calendar 6: 259 characters | - |  |

### What the account can reach

Can: all five calendars for reading: Calendar, Birthdays, United States holidays, Team Calendar, Work Calendar; creating events in Calendar, Team Calendar, Work Calendar.

Cannot: create events in Birthdays and United States holidays (canEdit false: READ_ONLY_CALENDAR); delete the default calendar Calendar; see events of Team Calendar and Work Calendar she does not attend, unless calendarIds is given to list_calendar_events.

### Unexpected behaviour

- create_calendar_event with no isInPersonMeeting stores isOnlineMeeting=1 although the baseline has 747 of 825 events with isOnlineMeeting=0; no onlineMeetingUrl is created
- create_calendar_event with an unknown category name or calendarId 999 fails with an error and writes nothing; a read-only calendar (2) is refused on create
- update_calendar_event with calendarId=2 (read-only Birthdays) moved event 826 there and was accepted; every later update of it failed with READ_ONLY_CALENDAR
- update_calendar_event with only startDateTime later than the old end failed (End time must be after start time); the ENVIRONMENT note that it keeps the old end matches this
- update_calendar_event with attendees deleted Deborah's organizer attendee row; a later update with isAllDay/isRecurring re-added her as accepted (new calendar_attendees row 3845)
- cancel_calendar_event with sendCancellation=false still wrote the cancellation mails; a second cancel prefixed the mail subject again ('Canceled: Canceled: ...') but the event title only once
- cancel_calendar_event comment is stored only in calendar_event_changes.comment, in no mail and no read tool
- accept/decline/tentatively_accept_meeting write nothing but Deborah's calendar_attendees row; they refuse the organizer and non-attendees; 5 baseline events have her as needsAction (ids 192, 197, 199, 206, 215)
- update_calendar renamed system calendar 3 'United States holidays' although canEdit is false
- delete_calendar removes the calendar's events too; create_calendar with an unknown colour name is rejected, a hex value is accepted and read back as the nearest colour name
- created events with recurrenceType weekly and no days stored the weekday of the start date; recurrence parameters were ignored when isRecurring was false
- list_calendar_events expands unbounded recurring probes up to the end of the range, with ids like '827_2025-10-21'
- baseline showAs has 'opaque' in 5 events, a value that create/update does not offer; baseline 61 events isRecurring=1 but only 2 recurrence_rules rows

## mail

### send_mail

Compose and send a new mail, or save it as a draft. Tools: `send_email`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `to` | array |  | verified | view_email: toRecipients | messages.toRecipients |  |
| `subject` | string |  | verified | list_emails: subject | messages.subject |  |
| `body` | string |  | verified | view_email: body | messages.body_content | send_email stores body_contentType=text |
| `cc` | array |  | verified | view_email: ccRecipients | messages.ccRecipients | search_emails cc filter returned nothing for evelyn.bailey@ although PROBE-mail-02 has her in cc; list_emails/search_emails do not return ccRecipients |
| `bcc` | array |  | verified | view_email: bccRecipients | messages.bccRecipients | list_emails/search_emails do not return bccRecipients |
| `saveAsDraft` | boolean | false | verified | search_emails: isDraft | messages.isDraft |  |
| `importance` | enum | "normal" | verified | list_emails: importance | messages.importance |  |

- view_email shows bcc to Deborah on her own mail
- the bcc/cc recipient entries have no name, only address (replies carry names)

### reply_to_mail

Reply to a mail (sender only, or all recipients) and send at once, or save as a draft. reply_to_email sends (replyAll flag picks reply-all); create_reply_draft and create_reply_all_draft save a draft. Tools: `reply_to_email`, `create_reply_draft`, `create_reply_all_draft`. Read with: `view_email`, `get_conversation_messages`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string/number |  | verified | get_conversation_messages: conversationId | messages.conversationId |  |
| `message` | string |  | verified | view_email: body | messages.body_content | the application appends the quoted original |
| `cc` | array |  | verified | view_email: ccRecipients | messages.ccRecipients |  |
| `bcc` | array |  | verified | view_email: bccRecipients | messages.bccRecipients |  |
| `replyAll` | boolean | false | verified | view_email: toRecipients | messages.toRecipients | create_reply_all_draft has the same effect as replyAll=true (6867 to all four) |

- no parameter sets subject or importance on a reply: importance stays normal, subject is 'Re: <original>'

### forward_mail

Forward a mail to people and send it at once (forward_email) or save it as a draft (create_forward_draft). Tools: `forward_email`, `create_forward_draft`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string/number |  | verified | view_email: subject | messages.subject |  |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `toRecipients` | array |  | verified | view_email: toRecipients | messages.toRecipients |  |
| `cc` | array |  | unusable |  |  | create_forward_draft accepts cc but stores nothing |
| `bcc` | array |  | unusable |  |  | create_forward_draft accepts bcc but stores nothing |


### send_saved_draft

Send a draft that is in Drafts. Tools: `send_draft`. Read with: `search_emails`, `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string/number |  | verified | search_emails: isDraft | messages.isDraft |  |


### mark_mail_read

Mark mails read or unread. Tools: `mark_email_read`. Read with: `list_emails`, `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: isRead | email_folders.isRead |  |
| `isRead` | boolean |  | verified | list_emails: isRead | email_folders.isRead | the grader ignores read marks of mails |


### file_mail_in_folder

Move mails into a folder (move_email, by folder name or id) or into Archive (archive_email). Tools: `move_email`, `archive_email`. Read with: `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | search_emails: folderId | messages.parentFolderId |  |
| `destinationFolder` | string |  | verified | search_emails: folderId | email_folders.folderId | accepts a folder name or an id |

- archive_email takes only messageIds and moves to Archive (175)
- a message of another user's mailbox (id 463) can be read with view_email but move_email fails ItemNotFound

### copy_mail

Copy mails into a folder. Tools: `copy_email`. Read with: `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | search_emails: folderId | messages.id |  |
| `destinationId` | string/number |  | verified | list_emails: id | email_folders.folderId |  |


### delete_mail

Delete mails (they go to Deleted Items). Tools: `delete_email`. Read with: `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | search_emails: folderId | messages.parentFolderId |  |

- delete is soft: the mail stays in Deleted Items

### flag_mail

Set the follow-up flag of mails. Tools: `flag_email`. Read with: `list_emails`, `view_email`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: flag.flagStatus | messages.flagStatus |  |
| `flagStatus` | enum |  | verified | list_emails: flag.flagStatus | messages.flagStatus |  |


### create_mail_folder

Create a mail folder, at the top or under a parent folder. Tools: `create_mail_folder`. Read with: `list_mail_folders`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | list_mail_folders: displayName | folders.displayName | a second folder with the same name was created (ids 526 and 528): no uniqueness |
| `parentFolderId` | string/number |  | write-only |  | folders.parentFolderId | no read tool returns the parent of a folder after creation (list_mail_folders lists subfolders flat) |

- a folder created by the tool has no messages; the mail tools use it by name or id

### manage_mail_category

Create, rename/recolour or delete a mail category (create_email_category, update_email_category, delete_email_category). Tools: `create_email_category`, `update_email_category`, `delete_email_category`. Read with: `list_email_categories`, `get_email_category`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `categoryId` | number |  | verified | get_email_category: id | categories.id |  |
| `displayName` | string |  | verified | list_email_categories: displayName | categories.displayName |  |
| `color` | enum | "preset0" | verified | get_email_category: color | categories.color | the application stores a hex colour, the tool shows the preset name |

- no tool assigns a category to a mail: messages.categories (a JSON list, e.g. ["Product","Confluence"] on 32 of Deborah's sent mails) cannot be set, and the categories table is not linked to it

### attach_file_to_mail

Attach a file (text, html or bytes) to a draft mail. Tools: `add_email_attachment`. Read with: `list_email_attachments`, `get_email_attachment`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string/number |  | verified | list_email_attachments: id | attachments.sourceId | works on drafts only; sent mail gives InternalServerError |
| `name` | string |  | verified | list_email_attachments: name | attachments.name |  |
| `textContent` | string |  | verified | get_email_attachment: contentBytes | attachments.filePath |  |
| `htmlContent` | string |  | verified | list_email_attachments: size | attachments.size |  |
| `contentBytes` | string |  | verified | list_email_attachments: size | attachments.size |  |
| `contentType` | string |  | verified | list_email_attachments: contentType | attachments.contentType |  |
| `isInline` | boolean |  | verified | list_email_attachments: isInline | attachments.isInline |  |


### make_task_from_mail

Create a to-do task from a mail. Tools: `create_task_from_email`. Read with: `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `emailId` | string/number |  | write-only |  | todo_tasks.title | mail tools do not show the created task |


### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `list_emails` | a folder (name or id), limit and offset | limit at most 100 (a larger value is rejected by the schema), default unknown; offset pages | newest first by receivedDateTime; a cut keeps the newest items; drafts (no received time) come last | 1,050 chars | limit 10: 10 items 10,207 chars; limit 40: 41,896 chars; limit 100: 105,883 chars (over the 100,000 cut); no text search | ccRecipients, bccRecipients, body | returns toRecipients, importance, isRead, flag, categories, bodyPreview, conversationId; only the first 200 characters of the body |
| `search_emails` | text query, folder, from, to, cc, dateFrom/dateTo, readStatus, hasAttachments | limit default 50; limit 200 returned 100 items (capped at 100) | newest first; drafts last; a cut keeps the newest | 1,050 chars | query 'dashboard' limit 50: 52,331 chars; limit 200: 100 items, 104,793 chars (cut) | ccRecipients, bccRecipients, body | cc filter returned nothing for evelyn.bailey@ though 6862 has her in cc, and for caleb.murphy@; from, to, folder, dates work; returns folderId and isDraft which list_emails also returns partly |
| `view_email` | an id | one mail | n/a | 2,200 chars | one mail 902-11,624 chars (a mail to 40 recipients is 11,624) | - | returns body, cc, bcc; any id, also mails outside Deborah's mailbox; markAsRead default false but opening marks conversation read per the environment notes |
| `get_conversation_messages` | a conversation id | limit/offset | drafts first in the one test (6866 first) | 1,830 chars | conversation 1875540042: 10 messages, 18,291 chars | ccRecipients, bccRecipients | includes drafts |
| `list_mail_folders` | none; Deborah's folders | none | by id | 100 chars | 7 folders 746 chars; 9 folders 971 chars | parentFolderId | totalItemCount counters are stale (Inbox shows 520, the database has 2683 rows for Deborah) |
| `list_email_attachments` | a message id | none | by id | 200 chars | 2 attachments: 417 chars | - |  |
| `get_email_attachment` | message id and attachment id or name | one | n/a | 200 chars | 172 chars with base64 content | - |  |
| `list_email_categories` | none | none | negative ids first (derived from message categories), then created ones | 80 chars | 56 items, 4,404 chars | - |  |
| `get_email_category` | an id | one | n/a | 80 chars | 73 chars | - | negative ids work |

### What the account can reach

Can: view_email on any message id (also mails not in her mailbox); her 7 standard folders and folders she creates; all 6 write tools on mails in her own mailbox.

Cannot: move_email on a mail outside her mailbox (ItemNotFound, id 463); add_email_attachment to a sent mail (InternalServerError).

### Unexpected behaviour

- send_email accepts an address that is not a user (nobody.real@cultivacore.com) and stores the mail
- create_forward_draft accepts cc and bcc but stores neither
- reply_all (flag or draft) removes Deborah from the recipients; replies and forwards are html with the quoted original, send_email is text
- a reply or forward keeps the original's conversationId; send_email starts a new conversation with conversationId = its own id
- importance of a draft is kept when the draft is sent
- copy_email makes a new messages row (new id) with the old times
- delete_email moves the mail to Deleted Items (172)
- mark_email_read true marks the whole conversation read; false only the one mail
- view_email on drafts: receivedDateTime and sentDateTime are null
- create_task_from_email flags the mail as a side effect
- list/search results hide cc and bcc; only view_email shows them
- search_emails limit above 100 returns 100 items
- the application stamps new mail with 2025-10-14T00:00:xx
- reply_all of 3053 raised the unreadItemCount of folder 190 from 13 to 84 (counters unreliable)
- Drafts folder counter shows 1 although 3 drafts exist
- Deborah's baseline mailbox has no mail with cc or bcc, no custom folders, no drafts and no attachments: cc, bcc, folder and attachment conventions have no precedent to learn from

## teams

### create_channel

Create a new channel in a team (also creates a files folder for it). Tools: `create_channel`. Read with: `get_channel`, `list_team_channels`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string|number |  | verified | list_team_channels: (channel listed under the team) | channels.teamId |  |
| `displayName` | string |  | verified | get_channel: displayName | channels.displayName | Same name twice in a team -> Conflict error |
| `description` | string |  | verified | get_channel: description | channels.description | when omitted the app stores '<displayName> channel'; list_team_channels also returns description |
| `membershipType` | string | "standard" | verified | get_channel: membershipType | channels.membershipType | private channel is still visible in list_team_channels for Deborah; list_team_channels does not return membershipType |

- channels.isFavoriteByDefault, moderationMode and layout are not settable; every new channel stores 0, anyone, posts
- get_channel returns isFavoriteByDefault but no tool sets it (value 1 on General and System Announcements, 0 elsewhere)

### post_channel_message

Post a new message in a team channel, or reply in a thread (replyToId). Tools: `send_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string|number |  | verified | get_channel_messages: (message listed under the channel of the team) | channel_messages.teamId |  |
| `channelId` | string|number |  | verified | get_channel_messages: (message listed under the channel) | channel_messages.channelId |  |
| `message` | string |  | verified | get_channel_message: body.content | channel_messages.bodyContent |  |
| `subject` | string |  | verified | get_channel_message: subject | channel_messages.subject |  |
| `replyToId` | string|number |  | verified | get_channel_message: replyToId | channel_messages.replyToId |  |

- every message is stored with importance=normal, messageType=message, bodyContentType=text; no parameter sets importance, mentions, attachments or pinning; get_channel_message returns importance (18 'high' messages exist, all System Bot)
- a message with html in the text is stored as plain text (bodyContentType=text); html appears only through update_channel_message contentType=html
- the body column is HTML in 168 existing messages (channel 6 General) written by seed data

### edit_channel_message

Change the text of one's own channel message. Tools: `update_channel_message`. Read with: `get_channel_message`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string|number |  | verified | get_channel_message: (item found under the team) | channel_messages.teamId |  |
| `channelId` | string|number |  | verified | get_channel_message: (item found under the channel) | channel_messages.channelId |  |
| `messageId` | string|number |  | verified | get_channel_message: id | channel_messages.id |  |
| `content` | string |  | verified | get_channel_message: body.content | channel_messages.bodyContent |  |
| `contentType` | string | "text" | verified | get_channel_message: body.contentType | channel_messages.bodyContentType |  |


### delete_channel_message

Soft delete a channel message. Tools: `delete_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string|number |  | verified | get_channel_message: (item no longer found) | channel_messages.deletedDateTime |  |
| `channelId` | string|number |  | verified | get_channel_message: (item no longer found) | channel_messages.deletedDateTime |  |
| `messageId` | string|number |  | verified | get_channel_message: id (absent after delete) | channel_messages.deletedDateTime |  |


### What reading costs

| read tool | finds items by | limit | order | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `get_channel_messages` | teamId and channelId only | limit 1-50, default 20; more than 50 is rejected by validation; no offset, no page, no text query, no date range | newest first; includes replies mixed in; the oldest messages are lost, a channel with 1,512 messages shows only the newest 50 (about 1 day for channel 7: 2025-10-09 to 2025-10-14) | 260 chars | channel 7 default: 20 items, 5,204 chars; limit 50: 50 items, 13,239 chars; limit 200 or 1000: rejected; channel 33 limit 50: 50 items, 11,998 chars; channel 37 limit 50: 7 items, 2,044 chars | body full text (only a 100-char preview), bodyContentType, importance, channelId | returns id, replyToId, subject, preview, createdDateTime, from; an agent sees only the last 50 messages of a channel, and must open each message with get_channel_message for the full text |
| `get_channel_message` | teamId, channelId and messageId | one message | n/a | 340 chars | one message: 315-518 characters | - | returns id, replyToId, subject, body{contentType,content}, createdDateTime, lastModifiedDateTime, from, importance, attachments, mentions; no channelId or teamId field |
| `get_channel` | teamId and channelId | one channel | n/a | 260 chars | one channel: 247-278 chars | - | returns membershipType, description, isFavoriteByDefault, createdDateTime |
| `list_team_channels` | teamId | none; all channels of the team (5 each for teams 2 and 9) | General and Announcements first in team 9; not by id or name (ids 6,37,7,8,9 for team 2) | 90 chars | team 2: 5 items, 438 chars; team 9: 5 items, 442 chars | membershipType, isFavoriteByDefault, createdDateTime | private and shared channels are listed too |

### What the account can reach

Can: teams Product (id 2: channels General, System Announcements, planning, projects, ship-it) and All Company (id 9: Announcements, General, System Announcements, random, wins): read, post, edit own, delete, create channels.

Cannot: teams Engineering (1), Sales (3), Marketing (4), Operations (5), HR (6), Finance (7), Customer Service (8): list_team_channels, get_channel, get_channel_messages, get_team, create_channel and send_channel_message all return Forbidden/Access denied.

### Unexpected behaviour

- send_channel_message with a text containing html tags stores bodyContentType=text; the tags stay as literal text
- send_channel_message with replyToId pointing to a missing message fails with InternalServerError, not a clear not-found, and writes nothing
- send_channel_message with a channel that is not in the given team returns 'Team ID does not match the channel's team'
- update_channel_message on another user's message returns OK with the text 'Access denied. You can only edit your own messages.' and changes nothing
- delete_channel_message is soft: the row stays with deletedDateTime, and the message vanishes from get_channel_message and get_channel_messages; update then says 'Message not found'
- create_channel without description stores '<displayName> channel' as the description
- create_channel with a name that exists in the team fails with Conflict; with a team of another department it returns OK with 'Access denied...' and writes nothing
- get_channel_messages limit above 50 is rejected by validation; there is no offset, so messages older than the newest 50 of a channel cannot be listed (a message can still be opened by id)
- channel 7 has messages in the DB dated up to 2025-10-18, after the application date 2025-10-14 (baseline query); I did not check whether the tools show them

