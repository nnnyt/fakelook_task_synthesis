**Situation**: Oliver Baker (Product) mailed Deborah on 2025-10-13 (message made by setup.py, referenced as $request) asking her to send the Product team a reminder about demo day prep, with the text and five named recipients; Gabriel Lopez is deliberately not named, because he is the cc lead in twin world w02b. The request is the "usual way" (hint as_usual).

**Anchors**: Past PRODUCT: Reminder / Weekly update / Summary mails 6861-6872 (patch.py); Oliver's request mail (setup.py returns {"request": id}); the five recipients are real Product members (Richard Bennett, Emily Bailey, Lisa Lewis, Michelle Garcia, Oliver Baker).

**Correct state**: exactly one new sent mail from Deborah to those five, body with Oliver's text, subject `PRODUCT: Reminder ...`, cc product-team@cultivacore.com, importance high.

**Solver's view**: lead is "Product team reminder"; discovery = search "demo day prep", view Oliver's mail, search "Reminder" (about 23k chars), view 4 PRODUCT reminders to see cc. Importance and subject are visible in the search results, cc only via view_email.

**Doubts**: the "Reminder" search also returns unrelated mails (e.g. an audit mail with normal importance) and Sales/Marketing reminders (consistent with the convention). Conditional rule: the else-branch (updates/summaries normal) is not exercised by this task. Twin w02b-t2 did not exist yet; it should copy instruction.md and setup.py.
