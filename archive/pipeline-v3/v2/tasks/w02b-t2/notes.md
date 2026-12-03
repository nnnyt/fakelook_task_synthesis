**Situation**: Oliver Baker (Product) mailed Deborah on 2025-10-13 (message 6898, from setup.py) asking her to send the Product team a reminder about demo day prep, with the text and five named recipients. Request is "the usual way" (hint as_usual). instruction.md and setup.py are copied from the twin w02a-t2.

**Anchors**: Past [PRODUCT] Reminder / Weekly update / Summary mails (patch.py), 7 reminders low importance, cc gabriel.lopez; message 6898; recipients are real Product members; lead Gabriel Lopez is not among them.

**Correct state**: exactly one new sent mail from Deborah to Richard Bennett, Emily Bailey, Lisa Lewis, Michelle Garcia, Oliver Baker, with Oliver's text, subject "[PRODUCT] Reminder ...", cc gabriel.lopez@cultivacore.com, importance low.

**Solver's view**: lead is "Product team reminder"; discovery = search "demo day prep", view 6898, search "Reminder" (about 23k chars), view 4 [PRODUCT] reminders (6869-6872) to see cc. Importance and subject visible in search results, cc only via view_email.

**Doubts**: "Reminder" search also returns other teams' reminders (consistent) and unrelated mails. The conditional rule's else-branch is not exercised. Spec rule text names {lead_email}; rubric hardcodes gabriel.lopez.
