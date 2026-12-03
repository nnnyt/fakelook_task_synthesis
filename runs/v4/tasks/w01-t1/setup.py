"""w01-t1: David Washington's mail that asks Deborah to send his two status mails this week, and
Logan Foster's mail with the figure that David's mail leaves open."""

ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
LOGAN = "logan.foster@cultivacore.com"

REQUEST = """Hi Deborah,

I am out from Monday until the 24th, and William and George are at the board offsite all week. You know both projects best outside Finance, so could you send this round of my two status mails for me on Tuesday? Each one goes to the same people as its last round, with one change: Caleb Cooper has handed Marketing's part of the expense migration to Penelope Alexander, so she gets that mail from now on and Caleb does not.

Expense System Migration - what to report:
The first three training sessions have run and 96 of 180 users are trained. The remaining sessions are in the week of 20 October. The old system goes read-only on 31 October as planned, and go-live stays 3 November.

Vendor Payment Automation - what to report:
(It would be due on Friday, but please send it together with the other one; I want the new test date known early.)
The first test payment run moves from 20 to 22 October, because the bank changed its test window. For the master data clean-up I do not have the latest count: Logan Foster will mail it to you on Monday, please report his number.

Thank you for covering.

David"""

FIGURE = """Hi Deborah,

David asked me to send you the count for the vendor payment mail you are sending for him: 1,032 of the 1,200 vendor records are clean as of this afternoon, that is 86%. The rest wait for bank details from the vendors themselves.

Logan"""


def apply(w):
    request = w.mail.add_mail("Cover for my two project mails next week", REQUEST, DAVID, [ME],
                              sent="2025-10-10 16:40", read=True, importance="normal")
    figure = w.mail.add_mail("Clean-up count for David's mail", FIGURE, LOGAN, [ME],
                             sent="2025-10-13 15:10", read=False, importance="normal")
    return {"request": request, "figure": figure}
