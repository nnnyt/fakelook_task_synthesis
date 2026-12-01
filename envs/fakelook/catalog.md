# Fakelook function catalog

Written by `python3 -m synth.catalog merge` from `catalog/*.json`. Do not edit.
91 of 99 parameters are verified (writable, readable through the tools, and visible in the database).

## calendar

### schedule_meeting

Create a calendar event, optionally recurring, and invite people to it. Tools: `create_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title |  |
| `startDateTime` | string |  | verified | get_calendar_event: startDateTime | calendar_events.startDateTime | stored with .000Z when isAllDay=true |
| `endDateTime` | string |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime |  |
| `calendarId` | string/number |  | verified | get_calendar_event: calendarId | calendar_events.calendarId | omitted: stored 1 (Deborah's own calendar) |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location |  |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.description | stored as plain text in both description and bodyHtml; existing events have <p>..</p> html |
| `attendees` | array of email strings |  | verified | get_calendar_event: attendees | calendar_attendees.email | attendee name stored as the email, not the person's name; type always required and no tool sets it |
| `isAllDay` | boolean | false | verified | get_calendar_event: isAllDay | calendar_events.isAllDay |  |
| `isInPersonMeeting` | boolean | false | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | the declared default false stored isOnlineMeeting=1 (online); true stores 0. get has no isInPersonMeeting field, it returns isOnlineMeeting (inverted); onlineMeetingUrl and provider stayed null |
| `importance` | string | "normal" | verified | get_calendar_event: importance | calendar_events.importance | also wrote low on a create (event 828), diff importance=low |
| `showAs` | string | "busy" | verified | get_calendar_event: showAs | calendar_events.showAs | workingElsewhere not written; existing data has value opaque which is not a declared choice |
| `reminderMinutesBeforeStart` | number | 15 | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes | read name differs from the db column |
| `responseRequested` | boolean | false | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | readable only through list_calendar_events |
| `allowForwarding` | boolean | false | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding | read name differs from the db column |
| `categories` | array of strings |  | verified | get_calendar_event: categories | calendar_events.categories | stored as JSON text in calendar_events.categories; event_categories table is not written |
| `isRecurring` | boolean | false | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | isRecurring=false with recurrenceType given wrote no recurrence_rules row |
| `recurrenceType` | string | "daily" | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern | monthly/yearly are stored as absoluteMonthly/absoluteYearly with dayOfMonth (and month); recurrence data is in recurrence_rules.pattern JSON, not in calendar_events |
| `recurrenceInterval` | integer | 1 | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern |  |
| `recurrenceDaysOfWeek` | array |  | verified | get_calendar_event: recurrence.pattern.daysOfWeek | recurrence_rules.pattern | event 827 starts Tuesday but the weekly rule was monday+wednesday; the first listed occurrence in list_calendar_events was 2025-10-22 (827_2025-10-22), the start day itself was not listed |
| `recurrenceEndDate` | string |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range | range.startDate was the event date on create and today (2025-10-14) on update |

- the organizer is stored as JSON in calendar_events.organizer; get returns it as organizer for created events, but null for seed events
- attendee type (required/optional) and per-attendee status exist but no create tool sets type
- isInPersonMeeting declared default false stores isOnlineMeeting=1; onlineMeetingUrl stays null
- sensitivity is 'normal' in all events and not a parameter

### edit_meeting

Change an existing calendar event: time, place, people, flags, move to another calendar, change recurrence. Tools: `update_calendar_event`. Read with: `get_calendar_event`, `list_calendar_events`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: id | calendar_events.id |  |
| `subject` | string |  | verified | get_calendar_event: subject | calendar_events.title |  |
| `startDateTime` | string |  | verified | get_calendar_event: start.dateTime | calendar_events.startDateTime | must be given together with endDateTime; with only a later start the tool fails with 'End time must be after start time' |
| `endDateTime` | string |  | verified | get_calendar_event: endDateTime | calendar_events.endDateTime |  |
| `calendarId` | string/number |  | verified | get_calendar_event: calendarId | calendar_events.calendarId |  |
| `location` | string |  | verified | get_calendar_event: location | calendar_events.location |  |
| `body` | string |  | verified | get_calendar_event: body | calendar_events.description | stored as plain text in both description and bodyHtml; existing events have <p>..</p> html |
| `attendees` | array of email strings |  | verified | get_calendar_event: attendees | calendar_attendees.email | attendee name stored as the email, not the person's name; type always required and no tool sets it; the list is replaced and the organizer is dropped; no mail was written on update |
| `isAllDay` | boolean |  | not-probed |  |  |  |
| `isInPersonMeeting` | boolean |  | verified | get_calendar_event: isOnlineMeeting | calendar_events.isOnlineMeeting | stored inverted in isOnlineMeeting; update with true changed 1->0 |
| `importance` | string |  | verified | get_calendar_event: importance | calendar_events.importance | also wrote low on a create (event 828), diff importance=low |
| `showAs` | string |  | verified | get_calendar_event: showAs | calendar_events.showAs | workingElsewhere not written; existing data has value opaque which is not a declared choice |
| `reminderMinutesBeforeStart` | number |  | verified | get_calendar_event: reminderMinutesBeforeStart | calendar_events.reminderMinutes | read name differs from the db column |
| `responseRequested` | boolean |  | verified | list_calendar_events: responseRequested | calendar_events.responseRequested | readable only through list_calendar_events |
| `allowForwarding` | boolean |  | verified | get_calendar_event: allowForwarding | calendar_events.isAllowForwarding | read name differs from the db column |
| `categories` | array of strings |  | verified | get_calendar_event: categories | calendar_events.categories | stored as JSON text in calendar_events.categories; event_categories table is not written |
| `isRecurring` | boolean |  | verified | get_calendar_event: isRecurring | calendar_events.isRecurring | the recurrence_rules startDate was today 2025-10-14, not the event date |
| `recurrenceType` | string |  | verified | get_calendar_event: recurrence.pattern.type | recurrence_rules.pattern | monthly/yearly are stored as absoluteMonthly/absoluteYearly with dayOfMonth (and month); recurrence data is in recurrence_rules.pattern JSON, not in calendar_events |
| `recurrenceInterval` | integer |  | verified | get_calendar_event: recurrence.pattern.interval | recurrence_rules.pattern |  |
| `recurrenceDaysOfWeek` | array |  | not-probed |  |  |  |
| `recurrenceEndDate` | string |  | verified | get_calendar_event: recurrence.range.endDate | recurrence_rules.range | range.startDate was the event date on create and today (2025-10-14) on update |

- the same row (calendar_events id 826) was updated, not a new one

### cancel_meeting

Cancel an event: it stays, with 'Canceled:' prefixed, and attendees are notified. Tools: `cancel_calendar_event`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: id | calendar_events.id |  |
| `comment` | string |  | write-only |  | calendar_event_changes.comment | not returned by get_calendar_event; the cancellation mail body may contain it (not checked) |
| `sendCancellation` | boolean |  | unusable |  |  | false did not stop the cancellation mails; no read tool returns the flag |


### delete_event

Delete a calendar event completely. Tools: `delete_calendar_event`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: id | calendar_events.id |  |

- probed on an event whose only attendee was Deborah; no mail was written; not probed with other attendees

### respond_to_invitation

Accept, decline or tentatively accept a meeting that Deborah is invited to. Tools: `accept_meeting`, `decline_meeting`, `tentatively_accept_meeting`. Read with: `get_calendar_event`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `eventId` | string/number |  | verified | get_calendar_event: id | calendar_events.id |  |

- accept/decline/tentative are three tools with only eventId: they set calendar_attendees.status (accepted/declined/tentative) and responseDateTime; verified on events 192, 197, 199 with get_calendar_event attendees[].status.response not re-read
- calendar_attendees has comment and proposedNewTime columns that no tool sets

### create_calendar

Create a new calendar. Tools: `create_calendar`. Read with: `get_calendar`, `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | db holds the hex value, the tools use the colour name |

- isDefault 0, canEdit 1, owner Deborah are fixed

### edit_calendar

Rename or recolour a calendar. Tools: `update_calendar`. Read with: `get_calendar`, `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string/number |  | verified | get_calendar: id | calendars.id |  |
| `name` | string |  | verified | get_calendar: name | calendars.name |  |
| `color` | string |  | verified | get_calendar: color | calendars.color | hex in db |


### delete_calendar

Delete a calendar. Tools: `delete_calendar`. Read with: `list_calendars`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `calendarId` | string/number |  | verified | list_calendars: id | calendars.id |  |

- calendar with events not probed

### Unexpected behaviour

- create_calendar_event with isInPersonMeeting omitted (declared default false) stored isOnlineMeeting=1 but onlineMeetingUrl null; isInPersonMeeting=true stored 0
- update_calendar_event with attendees replaced the whole list and deleted the organizer's own attendee row; no update mail was written
- update_calendar_event with only a later startDateTime failed with 'End time must be after start time' instead of keeping or shifting the end
- update_calendar_event set the recurrence startDate to the app date 2025-10-14, create set it to the event date
- a weekly recurring event created with daysOfWeek [monday,wednesday] on a Tuesday start did not list the Tuesday start day in list_calendar_events; occurrence ids look like 827_2025-10-22
- cancel_calendar_event with sendCancellation=false still wrote cancellation mails; subject double-prefixed 'Canceled: Canceled: ...'; the second cancel kept showAs, the first changed showAs tentative->free
- cancel_calendar_event renames the event (title prefix 'Canceled: ') and keeps the row, isCancelled=true in get
- delete_calendar_event also removed the earlier calendar_event_changes rows of the event
- attendees from create are stored with name equal to the email address
- get_calendar_event does not return responseRequested; list_calendar_events does
- list_calendar_events calendarIds must be strings; numbers fail validation
- colours: tools use names (orange), the database stores hex (#f07c47)
- all-day events written as ...T00:00:00Z are stored and returned as ...T00:00:00.000Z
- existing data: reminderMinutes is 15 and isAllowForwarding is 0 in all 825 events, categories empty in all, so no company convention is visible in these columns

## mail

### send_new_mail

Compose a new mail and send it to people, or save it as a draft instead of sending. Tools: `send_email`. Read with: `view_email`, `search_emails`, `get_email_mime`, `list_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `to` | array of string |  | verified | view_email: toRecipients | messages.toRecipients |  |
| `subject` | string |  | verified | view_email: subject | messages.subject |  |
| `body` | string |  | verified | view_email: body | messages.body_content |  |
| `cc` | array of string |  | verified | view_email: ccRecipients | messages.ccRecipients |  |
| `bcc` | array of string |  | verified | view_email: bccRecipients | messages.bccRecipients |  |
| `saveAsDraft` | boolean | false | verified | search_emails: isDraft | messages.isDraft | view_email does not return isDraft; search_emails returns it |
| `importance` | string | "normal" | verified | view_email: importance | messages.importance |  |

- messages has isDeliveryReceiptRequested and isReadReceiptRequested (0 on sent mail) but no tool sets them
- messages.inferenceClassification is always 'focused' for new mail; no tool sets it
- messages.replyTo exists; no tool sets it

### reply_to_mail

Reply and send at once, to the sender only or to all recipients of a mail (reply_to_email with replyAll). Tools: `reply_to_email`. Read with: `view_email`, `search_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | get_conversation_messages: conversationId | messages.conversationId |  |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `cc` | array of string |  | verified | view_email: ccRecipients | messages.ccRecipients |  |
| `bcc` | array of string |  | verified | view_email: bccRecipients | messages.bccRecipients |  |
| `replyAll` | boolean | false | verified | view_email: toRecipients | messages.toRecipients | replyAll is not stored; it shows only through toRecipients |


### draft_reply

Prepare a reply (create_reply_draft) or a reply-all (create_reply_all_draft) and keep it in Drafts without sending; send_saved_draft sends it. Tools: `create_reply_draft`, `create_reply_all_draft`. Read with: `view_email`, `search_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | get_conversation_messages: conversationId | messages.conversationId |  |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `cc` | array of string |  | verified | view_email: ccRecipients | messages.ccRecipients |  |
| `bcc` | array of string |  | verified | view_email: bccRecipients | messages.bccRecipients |  |


### forward_mail

Forward a mail to other people and send it at once (forward_email), or keep the forward as a draft (create_forward_draft). Tools: `forward_email`, `create_forward_draft`. Read with: `view_email`, `search_emails`, `get_conversation_messages`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | view_email: subject | messages.subject |  |
| `message` | string |  | verified | view_email: body | messages.body_content |  |
| `toRecipients` | array of string |  | verified | view_email: toRecipients | messages.toRecipients |  |
| `cc` | array of string |  | unusable | view_email: ccRecipients |  | only create_forward_draft has this parameter; the application accepts it and drops it. forward_email has no cc parameter. |
| `bcc` | array of string |  | unusable | view_email: bccRecipients |  | only create_forward_draft has this parameter; the application drops it |


### send_saved_draft

Send a draft that was saved earlier. Tools: `send_draft`. Read with: `search_emails`, `view_email`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | search_emails: folderId | messages.parentFolderId |  |


### attach_file_to_draft

Add a file to a draft mail. Tools: `add_email_attachment`. Read with: `list_email_attachments`, `get_email_attachment`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageId` | string|number |  | verified | list_email_attachments: id | attachments.sourceId |  |
| `name` | string |  | verified | list_email_attachments: name | attachments.name |  |
| `textContent` | string |  | verified | get_email_attachment: contentBytes | attachments.filePath | the attachments.content column stays empty; the content is in a file named in filePath |
| `htmlContent` | string |  | verified | get_email_attachment: contentBytes | attachments.filePath |  |
| `contentBytes` | string (base64) |  | verified | get_email_attachment: contentBytes | attachments.filePath |  |
| `contentType` | string |  | verified | list_email_attachments: contentType | attachments.contentType |  |
| `isInline` | boolean |  | verified | list_email_attachments: isInline | attachments.isInline |  |


### set_read_state

Mark mails read or unread. Tools: `mark_email_read`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of string|number |  | verified | view_email: isRead | email_folders.emailId |  |
| `isRead` | boolean |  | verified | view_email: isRead | email_folders.isRead |  |

- view_email has markAsRead (default false), a read tool that writes: with true it also marks the whole conversation read

### flag_mail_for_follow_up

Flag a mail for follow-up, mark the follow-up complete, or remove the flag. Tools: `flag_email`. Read with: `view_email`, `list_emails`, `search_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of string|number |  | verified | view_email: flag.flagStatus | messages.flagStatus |  |
| `flagStatus` | string |  | verified | view_email: flag.flagStatus | messages.flagStatus |  |

- messages has no flag due date or start date column; no tool sets one

### delete_mail

Delete mails: first call moves them to Deleted Items, a call on a mail already there deletes it for good. Tools: `delete_email`. Read with: `search_emails`, `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of string|number |  | verified | search_emails: folderId | email_folders.folderId |  |


### move_mail_to_folder

File mails in a folder: move to any folder (move_email) or archive (archive_email). Tools: `move_email`, `archive_email`. Read with: `search_emails`, `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of string|number |  | verified | search_emails: folderId | email_folders.folderId | seed messages.parentFolderId is NULL for 5816 of 6806 rows; the grader must use email_folders.folderId |
| `destinationFolder` | string |  | verified | search_emails: folderId | email_folders.folderId |  |


### copy_mail_to_folder

Put a copy of a mail in another folder. Tools: `copy_email`. Read with: `search_emails`, `list_emails`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `messageIds` | array of string|number |  | verified | search_emails: id | messages.id |  |
| `destinationId` | string|number |  | verified | search_emails: folderId | email_folders.folderId |  |


### create_mail_folder

Create a custom mail folder, top level or inside another folder. Tools: `create_mail_folder`. Read with: `list_mail_folders`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | list_mail_folders: displayName | folders.displayName |  |
| `parentFolderId` | string|number |  | write-only |  | folders.parentFolderId | only the create response shows the parent; list_mail_folders has no parent field, and there is no get-folder tool |


### create_mail_category

Create a mail category (a coloured label). Tools: `create_email_category`. Read with: `list_email_categories`, `get_email_category`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `displayName` | string |  | verified | get_email_category: displayName | categories.displayName |  |
| `color` | string |  | verified | get_email_category: color | categories.color |  |

- no tool puts a category on a mail: messages.categories (JSON text, e.g. ["Project","Status","Update"] on 100 mails) and message_categories (0 rows) cannot be written, so a category convention cannot be followed

### change_mail_category

Rename a mail category or change its colour. Tools: `update_email_category`. Read with: `get_email_category`, `list_email_categories`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `categoryId` | number |  | verified | get_email_category: id | categories.id |  |
| `displayName` | string |  | verified | get_email_category: displayName | categories.displayName |  |
| `color` | string |  | verified | get_email_category: color | categories.color |  |


### delete_mail_category

Delete a mail category. Tools: `delete_email_category`. Read with: `get_email_category`, `list_email_categories`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `categoryId` | number |  | verified | get_email_category: id | categories.id |  |


### turn_flagged_mail_into_task

Create a to-do task from a mail. Tools: `create_task_from_email`. Read with: `get_todo_task`.

| parameter | type | default | status | read as | stored in | note |
| --- | --- | --- | --- | --- | --- | --- |
| `emailId` | string|number |  | write-only |  | task_linked_resources.externalId | get_todo_task returns title and body copied from the mail but not the link to the mail |

- the tool description says 'from a flagged email' but an unflagged mail works

### Unexpected behaviour

- move_email description says Inbox can move only to deleted or archive; moving an inbox mail to 'junk' succeeded (email_folders 169->173)
- move_email to 'sent' (from Sent Items) reported 'moved to sent' success but the diff showed no change
- move_email from Drafts to archive was rejected with 'Allowed destinations: Deleted Items'
- move_email to an unknown folder was rejected (InvalidDestination); copy_email to an unknown folder failed with InternalServerError; create_mail_folder with an unknown parent was rejected (BadRequest)
- mark_email_read on one mail changed the read state of all mails in its conversation (messages 6801, 6802 and email_folders of 6800 changed when 6803 was marked read); view_email with markAsRead=true did the same for conversation 4410/4411/4412
- messages.isRead and email_folders.isRead are two columns; in the baseline they disagree on 1053 of 1306 inbox rows; mark_email_read(false) changed both columns, mark_email_read(true) changed email_folders for the mail and messages for other mails of the conversation
- seed messages have messages.parentFolderId NULL (5816 of 6806); the folder of a mail is in email_folders.folderId; move/archive/delete/copy also set messages.parentFolderId
- an email_folders row exists for Deborah and one for each recipient of a sent mail: all share one messages row. email_folders for Deborah also holds rows with folderId 519 and 520 (another user's folders) in the baseline
- create_forward_draft accepted cc and bcc and stored neither (ccRecipients and bccRecipients were empty on the saved draft)
- send_email stores body_contentType='text' even for an HTML body; reply and forward store 'html' with a quoted header block
- reply_to_email on a mail that Deborah sent herself (4416) put Deborah in toRecipients
- create_task_from_email works on an unflagged mail and flags it; a second call returns the same task; flag_email notFlagged on the mail then deleted the task
- flag_email has no due or start date; messages has no such column
- add_email_attachment on a mail that is not a draft failed with InternalServerError
- category colour is stored as hex ('#FF0000' for preset0, '#FF1493' for preset7, '#808080' for preset12) and returned as a preset name
- list_email_categories lists categories with negative ids that are not in the categories table; update_email_category on one is rejected
- send_email accepted an address outside the company (example.org); the mail was stored and sent with no error
- the application time is 2025-10-14T00:00; sent/receivedDateTime of new mail is 2025-10-14T00:0x:xx

