# Fakelook function catalog

Written by `python3 -m synth.catalog merge` from `catalog/*.json`. Do not edit.
110 of 125 parameters are verified (writable, readable through the tools, and visible in the database).

## calendar

### schedule_meeting

Create a calendar event (also in a shared calendar), optionally with attendees and a recurrence, and invite people. Tools: `create_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title |  |
| `startDateTime` | string (ISO) |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | on update a new start without a new end fails: 'End time must be after start time' when the old end is earlier |
| `endDateTime` | string (ISO) |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime |  |
| `calendarId` | string/number |  | verified | get_calendar_event: calendarId | calendar_events.calendarId |  |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location | a plain string is stored where existing rows hold a JSON displayName object |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.description |  |
| `attendees` | array of email strings |  | verified | get_calendar_event: attendees[].emailAddress.address | calendar_attendees.email | creating with attendees writes an invitation mail; creating also adds Deborah as accepted organizer |
| `isAllDay` | boolean | false | verified | get_calendar_event: isAllDay | calendar_events.isAllDay |  |
| `isInPersonMeeting` | boolean | false | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored inverted under another name: isInPersonMeeting=true gives isOnlineMeeting=0, not given gives 1 |
| `importance` | string | "normal" | verified | get_calendar_event: importance | calendar_events.importance |  |
| `showAs` | string | "busy" | verified | get_calendar_event: showAs | calendar_events.showAs |  |
| `reminderMinutesBeforeStart` | number | 15 | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes |  |
| `responseRequested` | boolean | false | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | only list_calendar_events returns it |
| `allowForwarding` | boolean | false | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding |  |
| `categories` | array of strings |  | verified | get_calendar_event: categories | calendar_events.categories |  |
| `isRecurring` | boolean | false | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | recurrence rule start date is today (2025-10-14) on update, the event start date on create; list_calendar_events expands a series into instances (id 827_2025-10-21) with isRecurring=false |
| `recurrenceType` | string | "daily" | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern (json: type) | monthly and yearly are stored as absoluteMonthly / absoluteYearly; dayOfMonth and month are stored but get does not return them |
| `recurrenceInterval` | integer | 1 | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern (json: interval) |  |
| `recurrenceDaysOfWeek` | array of day names |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern (json: daysOfWeek) | only used for weekly; daily/monthly rules store no days |
| `recurrenceEndDate` | string (YYYY-MM-DD) |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range (json: endDate) |  |

- each attendee has a type (required/optional) in calendar_attendees.type but no tool sets it: 2115 optional vs 1715 required in the data
- calendar_events.sensitivity, allowNewTimeProposals, hideAttendees, onlineMeetingUrl, onlineMeetingProvider have no parameter; existing: allowNewTimeProposals=1 in 812 of 825
- a recurring series cannot get a number of occurrences, the two existing series use numbered ranges

### change_meeting

Change an existing calendar event: fields, time, attendees, calendar (move) or recurrence. Same row is updated. Tools: `update_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | unusable |  |  | identifies the item; carries no convention |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title |  |
| `startDateTime` | string (ISO) |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | on update a new start without a new end fails: 'End time must be after start time' when the old end is earlier |
| `endDateTime` | string (ISO) |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime |  |
| `calendarId` | string/number |  | verified | get_calendar_event: calendarId | calendar_events.calendarId |  |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location | a plain string is stored where existing rows hold a JSON displayName object |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.description |  |
| `attendees` | array of email strings |  | verified | get_calendar_event: attendees[].emailAddress.address | calendar_attendees.email | update replaces the whole list and deletes Deborah's own row (diff: - calendar_attendees id=3835); no invitation mail on update |
| `isAllDay` | boolean |  | verified | get_calendar_event: isAllDay | calendar_events.isAllDay |  |
| `isInPersonMeeting` | boolean |  | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored inverted under another name: isInPersonMeeting=true gives isOnlineMeeting=0, not given gives 1 |
| `importance` | string |  | verified | get_calendar_event: importance | calendar_events.importance |  |
| `showAs` | string |  | verified | get_calendar_event: showAs | calendar_events.showAs |  |
| `reminderMinutesBeforeStart` | number |  | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes |  |
| `responseRequested` | boolean |  | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | only list_calendar_events returns it |
| `allowForwarding` | boolean |  | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding |  |
| `categories` | array of strings |  | verified | get_calendar_event: categories | calendar_events.categories |  |
| `isRecurring` | boolean |  | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | recurrence rule start date is today (2025-10-14) on update, the event start date on create; list_calendar_events expands a series into instances (id 827_2025-10-21) with isRecurring=false |
| `recurrenceType` | string |  | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern (json: type) | monthly and yearly are stored as absoluteMonthly / absoluteYearly; dayOfMonth and month are stored but get does not return them |
| `recurrenceInterval` | integer |  | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern (json: interval) |  |
| `recurrenceDaysOfWeek` | array of day names |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern (json: daysOfWeek) | only used for weekly; daily/monthly rules store no days |
| `recurrenceEndDate` | string (YYYY-MM-DD) |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range (json: endDate) |  |


### cancel_meeting

Cancel a calendar event: row is kept, title gets prefix 'Canceled: ', showAs becomes free, cancellation mails are written. Tools: `cancel_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | unusable |  |  | identifies the item; carries no convention |
| `comment` | string |  | write-only |  |  | stored only in calendar_event_changes, which no tool reads |
| `sendCancellation` | boolean |  | unusable |  |  | the flag changes nothing in the database |


### respond_to_invitation

Answer an invitation as Deborah: accept_meeting sets her status accepted, decline_meeting declined, tentatively_accept_meeting tentative. Tools: `accept_meeting`, `decline_meeting`, `tentatively_accept_meeting`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | unusable |  |  | the only parameter; the choice of tool is the convention carrier, no value to write. On own event (827) accept returns ErrorCalendarOrganizerCannotRespond |

- no comment or proposed new time can be given although calendar_attendees has comment and proposedNewTime columns

### delete_meeting

Delete a calendar event and its attendee rows. Tools: `delete_calendar_event`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | unusable |  |  | identifies the item; carries no convention |


### create_calendar

Create a personal calendar. Tools: `create_calendar`. Read with: `get_calendar`, `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | tool returns a color name for known hex values |

- calendars.isHidden, showAllEvents have no parameter

### change_calendar

Rename or recolor a calendar. Tools: `update_calendar`. Read with: `get_calendar`, `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string/number |  | unusable |  |  | identifies the item; carries no convention |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color |  |


### delete_calendar

Delete a calendar and all its events. Tools: `delete_calendar`. Read with: `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string/number |  | unusable |  |  | identifies the item; carries no convention |


### What reading costs

| read tool | finds items by | limit | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- |
| `get_calendar_event` | an event id only | one event | 7,759 chars | event 1 (about 50 attendees): 7,759 characters; event with 1 attendee: 1,279; with 3 attendees: 2,128 | responseRequested, recurrence.pattern.dayOfMonth and month (stored, not returned) | returns recurrence, which the list does not; does not return responseRequested, which the list does |
| `list_calendar_events` | a date range, calendar ids | none; returns every event in the range in full; a series is expanded into one instance per date | 5,000 chars | 1 day (2025-10-06): 2 items, 8,164 chars; one week (10-06..10-13): 13 items, 64,066; four weeks (09-15..10-13): 68 items, 369,301; no dates (next 7 days): 11 items, 62,768; one week with calendarIds 1,4,5: 25 items, 99,243; 1 day with one calendar and 3 events: 15,945 | recurrence (pattern, range) | no text search; items of one kind found only by listing days or weeks, oldest first; 100,000 characters cut off after about 20 events |
| `list_calendars` | nothing: returns all calendars | none | 210 chars | 5 calendars: 1,044 characters | - | returns color as a name |
| `get_calendar` | a calendar id only | one calendar | 259 chars | one calendar: 259 characters | - |  |

### Unexpected behaviour

- create_calendar_event with only required parameters stores isOnlineMeeting=1, although isInPersonMeeting declares default false and no online meeting URL exists; responseRequested stores 0 (the tool declares false) while 818 of 825 existing events have 1
- create_calendar_event with an attendee list always adds Deborah as organizer (accepted) and stores each attendee's name as the email address
- attendees that are no user (nobody@nowhere.com) are accepted without error
- update_calendar_event with only startDateTime fails when the old end is earlier than the new start ('End time must be after start time'), nothing written
- update_calendar_event with attendees replaces the whole list and deletes Deborah's organizer row; it writes no invitation mail
- update_calendar_event with isRecurring=true writes a recurrence rule starting today (2025-10-14) instead of the event's start date; isRecurring=false deletes the rule
- monthly and yearly recurrences are stored as absoluteMonthly/absoluteYearly with dayOfMonth/month taken from the start; get_calendar_event does not return those two
- cancel_calendar_event keeps the row, prefixes the title 'Canceled: ', sets showAs=free; the mail subjects get the prefix twice ('Canceled: Canceled: <title>'); a second cancel writes another change row and mails but no second prefix
- cancel_calendar_event sendCancellation=false still writes the cancellation mails to the attendees; the comment is not in any mail
- get_calendar_event returns isCancelled=true after a cancel although calendar_events has no such column
- list_calendar_events returns responseRequested, get_calendar_event does not; list returns location as an object, get as a plain string for a value written by the tools
- list_calendar_events expands a recurring event into instances with ids like 827_2025-10-21 and isRecurring=false
- accept_meeting on an event Deborah organizes fails with ErrorCalendarOrganizerCannotRespond; the three response tools write a mail only into Deborah's own folder
- update_calendar renamed the read-only system calendar Birthdays (canEdit=false) without error
- delete_calendar on a calendar with events deletes the events too; the default calendar cannot be deleted
- category names that are not in get_calendar_categories are rejected on create and update; calendar ids that do not exist are rejected

## mail

### send_mail

Compose a new mail and send it, or save it as a draft. Tools: `send_email`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `to` | array of string |  | verified | view_email: toRecipients | messages.toRecipients | an address that is not a user (nobody.here@cultivacore.com) was accepted and stored; no delivery row for it |
| `subject` | string |  | verified | view_email: subject | messages.subject |  |
| `body` | string |  | verified | view_email: body | messages.body_content | the tool stores plain text as body_contentType=text; replies and forwards are stored as html |
| `cc` | array of string |  | verified | view_email: ccRecipients | messages.ccRecipients | not returned by list_emails or search_emails; get_email_mime shows it as Cc header |
| `bcc` | array of string |  | verified | view_email: bccRecipients | messages.bccRecipients | not returned by list_emails or search_emails; get_email_mime does not show it |
| `saveAsDraft` | boolean | false | verified | search_emails: isDraft | messages.isDraft |  |
| `importance` | string | "normal" | verified | view_email: importance | messages.importance |  |

- a draft lives in folder 171 of Deborah and has no sent/received time

### reply_to_mail

Reply (or reply to all) to an existing mail and send at once. Tools: `reply_to_email`. Read with: `view_email`, `list_emails`, `search_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | get_conversation_messages: conversationId | messages.conversationId | an id that does not exist: ItemNotFound, nothing written |
| `message` | string |  | verified | get_conversation_messages: body | messages.body_content |  |
| `cc` | array of string |  | verified | view_email: ccRecipients | messages.ccRecipients | not returned by list_emails, search_emails, get_conversation_messages |
| `bcc` | array of string |  | verified | view_email: bccRecipients | messages.bccRecipients | not returned by list_emails, search_emails, get_conversation_messages |
| `replyAll` | boolean | false | verified | view_email: toRecipients | messages.toRecipients |  |


### save_reply_draft

Create a draft reply or reply-all without sending it. Tools: `create_reply_draft`, `create_reply_all_draft`. Read with: `view_email`, `list_emails`, `search_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | search_emails: conversationId | messages.conversationId | create_reply_all_draft and create_reply_draft differ only in recipients: on 6803 both gave the sender only |
| `message` | string |  | verified | get_conversation_messages: body | messages.body_content |  |
| `cc` | array of string |  | verified | view_email: ccRecipients | messages.ccRecipients | not returned by list_emails or search_emails |
| `bcc` | array of string |  | verified | view_email: bccRecipients | messages.bccRecipients | not probed on create_reply_all_draft |


### save_forward_draft

Create a draft that forwards a mail, without sending. Tools: `create_forward_draft`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | search_emails: conversationId | messages.conversationId |  |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `toRecipients` | array of string |  | verified | view_email: toRecipients | messages.toRecipients |  |
| `cc` | array of string |  | unusable |  |  | the tool accepts cc but drops it; create_reply_draft stores it |
| `bcc` | array of string |  | unusable |  |  | the tool accepts bcc but drops it |


### forward_mail

Forward an existing mail to other people and send at once. Tools: `forward_email`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | search_emails: conversationId | messages.conversationId |  |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `toRecipients` | array of string |  | verified | view_email: toRecipients | messages.toRecipients |  |

- forward_email has no cc or bcc parameter

### send_saved_draft

Send a draft that was saved earlier. Tools: `send_draft`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | view_email: sentDateTime | messages.isDraft |  |


### mark_mail_read

Mark mails read or unread. Tools: `mark_email_read`. Read with: `list_emails`, `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: isRead | email_folders.isRead |  |
| `isRead` | boolean |  | verified | list_emails: isRead | email_folders.isRead | the grader ignores read marks |


### flag_mail

Flag a mail for follow-up, clear the flag or mark it complete. Tools: `flag_email`. Read with: `view_email`, `list_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | view_email: id | messages.id |  |
| `flagStatus` | string |  | verified | view_email: flag.flagStatus | messages.flagStatus |  |


### move_mail

Move mails to another folder (system or custom). Tools: `move_email`. Read with: `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: id | email_folders.emailId |  |
| `destinationFolder` | string |  | verified | list_emails: folder (the request argument) | email_folders.folderId | the folder is the argument of the read tool, not a field of the item; search_emails returns folderId |

- the tool description restricts moves by source folder; only Inbox -> custom folder was tried

### copy_mail

Copy mails into another folder. Tools: `copy_email`. Read with: `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: id | messages.id |  |
| `destinationId` | string|number |  | verified | list_emails: folder (the request argument) | email_folders.folderId |  |


### archive_mail

Move mails to the Archive folder. Tools: `archive_email`. Read with: `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: id | email_folders.folderId |  |


### delete_mail

Delete mails (first to Deleted Items, then for good). Tools: `delete_email`. Read with: `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array |  | verified | list_emails: id | email_folders.folderId |  |


### create_mail_folder

Create a custom mail folder, top level or under another folder. Tools: `create_mail_folder`. Read with: `list_mail_folders`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | list_mail_folders: displayName | folders.displayName |  |
| `parentFolderId` | string|number |  | write-only |  | folders.parentFolderId | no read tool returns the parent; id 99999 gives 'InternalServerError: Failed to create folder' |


### create_mail_category

Create a mail category. Tools: `create_email_category`. Read with: `list_email_categories`, `get_email_category`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | get_email_category: displayName | categories.displayName |  |
| `color` | string |  | verified | get_email_category: color | categories.color | the database holds a hex, the tools show presetN |

- no tool puts a category on a mail; mails carry names in messages.categories (e.g. ["Project","Status","Update"] on 100 mails) that are not rows of categories

### edit_mail_category

Rename a mail category or change its color. Tools: `update_email_category`. Read with: `get_email_category`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `categoryId` | number |  | verified | get_email_category: id | categories.id |  |
| `displayName` | string |  | verified | get_email_category: displayName | categories.displayName |  |
| `color` | string |  | verified | get_email_category: color | categories.color |  |


### delete_mail_category

Delete a mail category. Tools: `delete_email_category`. Read with: `list_email_categories`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `categoryId` | number |  | verified | list_email_categories: id | categories.id |  |


### attach_file_to_draft

Add an attachment to a draft mail. Tools: `add_email_attachment`. Read with: `list_email_attachments`, `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | list_email_attachments: id | attachments.sourceId |  |
| `name` | string |  | verified | list_email_attachments: name | attachments.name |  |
| `textContent` | string |  | verified | list_email_attachments: size | attachments.size | content not read back |
| `htmlContent` | string |  | not-probed |  |  |  |
| `contentBytes` | string |  | not-probed |  |  |  |
| `contentType` | string |  | verified | list_email_attachments: contentType | attachments.contentType |  |
| `isInline` | boolean |  | verified | list_email_attachments: isInline | attachments.isInline |  |


### create_task_from_email

Turn a mail into a to-do task. Tools: `create_task_from_email`. Read with: `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `emailId` | string|number |  | write-only |  | task_linked_resources.externalId | no mail-area read tool shows the link; the task is read through the todo area (not explored) |


### What reading costs

| read tool | finds items by | limit | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- |
| `list_emails` | a folder (name), offset | limit max 100 (160 and 2000 are rejected by the schema); offset pages; newest first | 1,000 chars | limit 10: 10 items 10,245 chars; limit 40: 40 items 42,101; sent limit 40: 39,762; limit 100 sent: 101,443; limit 100 inbox at offset 200: 108,535 (over the 100,000 cut); growth is linear | ccRecipients, bccRecipients, body | no text search, a page of 100 is already over the cut-off |
| `search_emails` | a text query, folder, from, to, dateFrom/dateTo, readStatus, hasAttachments | default 50; asked 200 and 400: 100 items only | 990 chars | 'Looker' default: 50 items 49,382; limit 200: 100 items 98,918; limit 400: 100 items; from emily.bailey with a month range: 18 items 18,519 | ccRecipients, bccRecipients, body | the cc filter returned nothing in 4 tries (even for mails with cc: sent folder, and an existing mail with cc); the to filter finds existing mails but not those written by the tools (their toRecipients have no name); no offset |
| `get_conversation_messages` | a conversationId | limit/offset pages | 1,870 chars | conversation 6800: 10 items 18,683; limit 2 returns body, parentFolderId, total | ccRecipients, bccRecipients | returns the body in full |
| `view_email` | an id | one item | 899 chars | 6862: 899 chars; mail 1 (74 recipients, long body): 11,624 | - | item size is 899 for a short mail and 11,624 for mail 1 (74 recipients, long body); returns ccRecipients and bccRecipients, the only reader of bcc |
| `list_mail_folders` | nothing | none | 110 chars | 7 system folders 746 chars; with my two folders 9 | parentFolderId |  |
| `list_email_categories` | nothing | none | 80 chars | 56 built-in categories 4,404 chars; my created ones appear after them | - |  |
| `get_email_category` | a category id | one item | 70 chars | 70 chars | - |  |
| `list_email_attachments` | a message id | one item per attachment | 206 chars | one attachment 206 chars | - |  |

### Unexpected behaviour

- send_email, reply and forward stores toRecipients/ccRecipients/bccRecipients without names ({emailAddress:{address}}), existing mails have names; the to filter of search_emails then misses the new mails (search 'to donna.ford' in sent found 24 old mails, not 6862)
- search_emails cc filter returned 'No emails found' every time, also for a sent mail with cc james.henderson and for an existing mail with cc
- search_emails limit above 100 is cut to 100 items; list_emails rejects limit above 100
- create_forward_draft accepts cc and bcc but stores neither; create_reply_draft stores both
- reply_to_email with replyAll true on a mail with 74 recipients addressed 74; without replyAll 1 recipient
- copy_email writes a new messages row (a new id) with the original's fields; the id is not the original's
- archive_email on 4416 worked on a mail in Sent Items: it moves from any folder
- delete_email first moves to Deleted Items; deleting again removes the email_folders row but not the messages row
- mark_email_read on 4415 marked 4416 (same conversation) read as well
- create_task_from_email also flags the mail (flagStatus=flagged) and creates the to-do list 'Tasks'
- a bcc is visible to the sender through view_email but not through list/search
- sent mails get body_contentType text while replies and forwards are html with the quoted original
- create_mail_folder with a parent that does not exist: InternalServerError, nothing written; move_email with an unknown folder: InvalidDestination, nothing written
- update_email_category/create colors are stored as hex in categories.color while the tools show presetN; no tool assigns a category to a mail
- sending to an address that is no user is accepted (no delivery row, no bounce)

## teams

### create_channel

Create a channel in a team; also creates a folder for it in the team's drive. Tools: `create_channel`. Read with: `get_channel`, `list_team_channels`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | list_teams: id | channels.teamId | identifies where the item goes; not a convention |
| `displayName` | string |  | verified | get_channel: displayName | channels.displayName | duplicate name in one team is rejected |
| `description` | string |  | verified | get_channel: description | channels.description | the application fills a description when none is given, unlike existing data which mostly has none |
| `membershipType` | string | "standard" | verified | get_channel: membershipType | channels.membershipType | private channel still appears in Deborah's list_team_channels |

- channels.isFavoriteByDefault (18 of 45 are 1) is stored 0 and no tool sets it; get_channel returns it
- channels.moderationMode and layout are always anyone/posts; no tool sets them
- get_team returns visibility, which no tool sets

### post_channel_message

Post a new top-level message in a channel, optionally with a subject. Tools: `send_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | list_teams: id | channels.teamId | identifies where the item goes; not a convention |
| `channelId` | string/number |  | verified | get_channel_messages: (listed under the channel) | channel_messages.channelId | identifies where the item goes; channel 1 (team 1) is Forbidden |
| `message` | string |  | verified | get_channel_message: body.content | channel_messages.bodyContent | also shown cut to about 100 characters as preview in get_channel_messages |
| `subject` | string |  | verified | get_channel_message: subject | channel_messages.subject | the application stores messageType='message' for every message sent, also with a subject; existing subject messages have 'regular' |
| `replyToId` | string/number |  | unusable |  |  | not part of posting a new message; probed in reply_in_thread |

- channel_messages.importance (high in 67 of 21,637 messages) is returned by get_channel_message but no tool sets it; every sent message is normal
- bodyContentType html (187 existing messages) can only be set by update_channel_message

### reply_in_thread

Reply to an existing channel message; it is posted as a threaded reply of that message. Tools: `send_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | list_teams: id | channels.teamId | identifies where the item goes; not a convention |
| `channelId` | string/number |  | verified | get_channel_messages: (listed under the channel) | channel_messages.channelId | replyToId from another channel (7): InternalServerError 'Failed to create message', nothing written |
| `message` | string |  | verified | get_channel_message: body.content | channel_messages.bodyContent |  |
| `subject` | string |  | verified | get_channel_message: subject | channel_messages.subject |  |
| `replyToId` | string/number |  | verified | get_channel_message: replyToId | channel_messages.replyToId | reply to a reply is not probed; existing replyToId points to a thread root |


### edit_channel_message

Change the text of an existing channel message the user wrote. Tools: `update_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | list_teams: id | channels.teamId | identifies where the item goes; not a convention |
| `channelId` | string/number |  | verified | get_channel_message: id | channel_messages.channelId | identifies the item |
| `messageId` | string/number |  | verified | get_channel_message: id | channel_messages.id | identifies the item; only own messages |
| `content` | string |  | verified | get_channel_message: body.content | channel_messages.bodyContent | lastModifiedDateTime changes (null -> time) |
| `contentType` | string | "text" | verified | get_channel_message: body.contentType | channel_messages.bodyContentType | omitting it resets an html message to text |


### delete_channel_message

Soft-delete a channel message: the row stays, deletedDateTime is set. Tools: `delete_channel_message`. Read with: `get_channel_message`, `get_channel_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `teamId` | string/number |  | verified | list_teams: id | channels.teamId | identifies where the item goes; not a convention |
| `channelId` | string/number |  | verified | get_channel_message: id | channel_messages.channelId | identifies the item |
| `messageId` | string/number |  | verified | get_channel_message: id | channel_messages.deletedDateTime | identifies the item; the effect (deletedDateTime) is visible only as the item disappearing; updating a deleted message: 'Message not found' |


### What reading costs

| read tool | finds items by | limit | one item | measured | fields it leaves out | note |
| --- | --- | --- | --- | --- | --- | --- |
| `get_channel_messages` | team id and channel id only | limit default 20, maximum 50 (limit 200 and 1000 rejected by validation); no offset or paging, newest first, so only the newest 50 messages of a channel can be seen | 260 chars | default: 20 items, 5,195 characters; limit 50: 50 items, 13,215 characters (about 260 characters per item, body cut to about 100 characters) | body.contentType, importance, lastModifiedDateTime, mentions, attachments, full body text | no text search; includes replies in the same flat list with replyToId; channel 6 of team 2 has 2,668 messages |
| `get_channel_message` | team id, channel id and message id | one item | 380 chars | one message: 338 to 399 characters | channelId, teamId | returns the full body, contentType, importance |
| `get_channel` | team id and channel id | one item | 276 chars | one channel: 253 to 276 characters | - | the only tool that returns membershipType and isFavoriteByDefault |
| `list_team_channels` | team id | none; every channel of the team | 90 chars | team 2: 5 channels, 438 characters; 8 channels, 741 characters | membershipType | returns id, displayName, description only |

### Unexpected behaviour

- get_team, list_team_channels, get_channel, get_channel_messages and send on teams other than 2 and 9 return 'Forbidden: Access denied'; create_channel on teams 1 and 999 returns OK with the text 'Access denied...' and writes nothing (an OK result, not a tool error)
- create_channel without description stores '<displayName> channel'; existing channels mostly have none (35 of 45)
- create_channel with an existing name in the team fails with Conflict; nothing written
- create_channel also inserts a drive folder (drive_items) and links it in channels.filesFolderId
- send_channel_message with a replyToId that does not exist, or that is in another channel, fails with a generic InternalServerError 'Failed to create message'
- send_channel_message always stores messageType 'message' and importance 'normal', and bodyContentType 'text', even if the message contains HTML; existing subject messages are messageType 'regular'
- a reply writes an activities row for the author of the replied message and a followed_threads row for Deborah
- update_channel_message without contentType sets bodyContentType back to text (an html message became text); with content only the same row is changed and lastModifiedDateTime is set
- update_channel_message on another user's message: 'You can only edit your own messages' (OK result, no write)
- delete_channel_message is a soft delete (deletedDateTime); a deleted message is 'not found' to get_channel_message, update and the list
- get_channel_messages shows at most 50 items and has no offset, so older messages of a busy channel cannot be reached by it
- private channel created by Deborah appears in her list_team_channels
- get_channel_messages previews cut message text to about 100 characters

