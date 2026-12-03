"""w02-t3: Grace Watson's mail that asks for a card of the new account lead at a design vendor, and
that person's own mail of introduction, whose signature has her title and numbers."""

ME = "deborah.hamilton@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
RENATA = "renata.kowalczyk@cd-studio.com"

INTRO = """Dear Grace, dear Deborah,

a short note to introduce myself: from Monday 20 October I look after your account here at the studio. Harold Morales moves to another client and is handing everything over to me this week; Gregory Ford and Anna Baker stay on your projects as before, so nothing changes in the day-to-day work.

I will send an invitation for a handover call in the week of the 20th. Until then you reach me best on my direct line, and on the mobile when I am travelling.

Kind regards
Renata

Renata Kowalczyk
Account Director
Direct: +1 602 555 0147
Mobile: +1 602 555 0192"""

REQUEST = """Hi Deborah,

you will have seen Renata Kowalczyk's mail from Friday: she takes over our account at Creative Design from Harold Morales on the 20th. She is not in our contacts yet. Could you have her added before the handover call next week, with her title, her mail address and both phone numbers? Everything is in her signature.

Please leave Harold in there for now. He stays reachable until the Q3 invoices are closed.

Thanks
Grace"""


def apply(w):
    intro = w.mail.add_mail("Your new contact for the account from 20 October", INTRO, RENATA, [GRACE, ME],
                            sent="2025-10-10 14:12", read=True, from_name="Renata Kowalczyk")
    request = w.mail.add_mail("New account lead at Creative Design", REQUEST, GRACE, [ME],
                              sent="2025-10-13 09:20", read=False)
    return {"request": request, "intro": intro}
