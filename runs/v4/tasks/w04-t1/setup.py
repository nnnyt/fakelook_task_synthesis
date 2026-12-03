"""w04-t1: the mail in which Lucas Wilson says what is left of the Q4 contractor budget.

The request mail itself (Michelle Garcia, 'Please approve: contractor extension for the
design sprint', 2025-10-13, not answered yet) is part of the world; it is looked up here
so that the solutions can name it.
"""

ME = "deborah.hamilton@cultivacore.com"
LEAD = "lucas.wilson@cultivacore.com"

BUDGET = """Hi Deborah,

Finance closed the September books, so here is what Product has left for contractors until the end of Q4:

- Research: $2,100
- Design: $3,600
- Documentation: $900

These are hard limits. Whatever does not fit has to wait for the January budget, and the lines cannot be moved between each other.

Lucas"""


def apply(w):
    request = w.one("select id from messages where subject = ? and from_address = ?",
                    "Please approve: contractor extension for the design sprint", "michelle.garcia@cultivacore.com")["id"]
    budget = w.mail.add_mail("Contractor budget left for Q4", BUDGET, LEAD, [ME], sent="2025-10-09 16:20", read=True)
    return {"request": request, "budget": budget}
