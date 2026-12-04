"""w04-t2: Deborah's notes on Oliver Baker's positioning one-pager, mailed to herself the evening before.

The request mail itself ('Please review: positioning one-pager for the partner webinar',
Oliver Baker, 2025-10-11, not answered) is part of the world. One of the notes points to a
mail of the base data: Oliver's Looker retention brief of Friday 10 October (82% for October).
"""

NOTES = """Read Oliver's positioning one-pager for the partner webinar on the train. What he should change:

1. Headline: "the only platform your partners need" is too broad. Lead with the Smart Sync integration, that is what the partners keep asking about.

2. Proof points box: the retention rate in there is last month's. The October rate is in the Looker retention brief he sent me on Friday. Give him the number from there.

3. Take the price of the Insights add-on out. The seat floor is not settled with Finance, so we do not show a price to partners yet.

The rest reads well and can stay as it is."""


def apply(w):
    request = w.one(
        "select id from messages where subject = ? and sender_address = ?",
        "Please review: positioning one-pager for the partner webinar", "oliver.baker@cultivacore.com")["id"]
    notes = w.mail.add_mail("Notes: Oliver's one-pager for the partner webinar", NOTES,
                            w.me["email"], [w.me["email"]], sent="2025-10-13 21:40", read=True)
    return {"request": request, "notes": notes}
