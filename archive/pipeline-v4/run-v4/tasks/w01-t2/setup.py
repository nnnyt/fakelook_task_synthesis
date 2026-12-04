"""w01-t2: William Fernandez (VP of Finance) is out and asks Deborah to send this round's
FY26 Budget Planning status mail in his place, with one more stakeholder."""

ME = "deborah.hamilton@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"

BODY = """Hi Deborah,

a favour: I am out from tomorrow until Friday, and David and George are with the auditors all week. Could you send this round's FY26 Budget Planning status mail to the stakeholders for me tomorrow? You sat in the Product round, so you know the picture as well as I do. It is Finance's update, not a Product one - you are only the one sending it for us this round.

What to report:
- The review rounds with Product and Engineering are done, so all seven departments are through.
- The gap to the target envelope is down to 0.8%.
- Final numbers go back to the departments by 24 October.
- George takes the consolidated plan to the board on 28 October.

It goes to the same stakeholders as my last one. Please add Cameron Bryant (cameron.bryant@cultivacore.com) as well - Sales asked to be on it from now on.

Thanks a lot,
William"""


def apply(w):
    request = w.mail.add_mail("Can you cover the budget planning update for me tomorrow?", BODY, WILLIAM, [ME],
                              sent="2025-10-13 16:40", importance="normal")
    return {"request": request}
