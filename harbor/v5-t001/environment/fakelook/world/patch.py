"""The world of t001: the Finance team's mails in Deborah's mailbox, and David Washington's request."""

ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
GEORGE = "george.nelson@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"


def addr(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


# The stakeholders of the three Finance projects that are running (all of them people of the base data).
CARDS = [ME, GEORGE, WILLIAM] + [addr(n) for n in ("Owen Walker", "Logan Foster", "Olivia Anderson", "Ella Rodriguez")]
VENDOR = [ME, DAVID, addr("Owen Walker"), addr("Grace Watson")]
EXPENSE = [ME, DAVID, WILLIAM] + [addr(n) for n in ("Olivia Anderson", "Lucas Ward", "Cameron Bryant", "Matthew Kelly", "Amelia Levy",
                                                    "Joseph Moore", "Mark Alexander", "Ella Rodriguez")]

CARD_ROUNDS = [
    ("2025-09-01 09:12", "Hi all,\n\nfirst round on the Procurement Card Rollout: company cards for small purchases, so that fewer of them need a purchase order.\n\n"
     "- Provider: the contract with the bank is signed.\n"
     "- Scope: 40 cards in the first wave, for Operations and HR.\n"
     "- Next: the spending rules go to George for sign-off this week.\n\nNo risks so far.\n\nDavid"),
    ("2025-09-08 10:31", "Hello all,\n\nwhere the Procurement Card Rollout stands this week:\n\n"
     "- Spending rules: signed off (500 per purchase, 2,000 per month).\n"
     "- Card holders: Operations named 22 people, HR is still collecting names.\n"
     "- Booking: I am setting up the card account in the ledger with William.\n\nNothing blocked.\n\nDavid"),
    ("2025-09-15 09:47", "Hi all,\n\nthis week on the Procurement Card Rollout:\n\n"
     "- Card holders: the list for the first wave is complete, 38 people.\n"
     "- Cards: ordered on Thursday, delivery takes about two weeks.\n"
     "- Receipts: the upload from the phone works in the test account.\n\nDavid"),
    ("2025-09-22 11:05", "Hi all,\n\nProcurement Card Rollout, week four:\n\n"
     "- Cards: the bank confirmed delivery for 1 October.\n"
     "- Training: two 30-minute sessions for card holders, 2 and 3 October; Olivia sends the invitations.\n"
     "- Booking: the first test statement was imported without errors.\n\nDavid"),
    ("2025-09-29 09:20", "Hello all,\n\nProcurement Card Rollout this week:\n\n"
     "- Cards: 38 cards arrive on Wednesday and are handed out at the training sessions.\n"
     "- Receipts: reminders go out automatically after five days without a receipt.\n"
     "- Open: the merchant categories that stay blocked; Ella and Logan send me their lists.\n\nDavid"),
    ("2025-10-06 10:02", "Hi all,\n\nProcurement Card Rollout this week:\n\n"
     "- Cards: 35 of 38 handed out, the last three follow this week.\n"
     "- First purchases: 61 in the first four days, 9 still without a receipt.\n"
     "- Blocked merchant categories are configured as agreed.\n\nDavid"),
    ("2025-10-13 09:41", "Hi all,\n\nProcurement Card Rollout this week:\n\n"
     "- All 38 cards are in use; 214 purchases so far, 12 without a receipt after the reminder.\n"
     "- The first monthly statement comes on 31 October; I will report how the booking went.\n"
     "- Second wave (Marketing and Sales): planning starts in November.\n\nDavid"),
]

VENDOR_ROUNDS = [
    ("2025-08-28 14:15", "Hi Owen, Grace, David, Deborah,\n\nVendor Payment Automation after the first two weeks: the payment file format is agreed with the bank, "
     "and 310 of about 1,200 vendors have confirmed their bank details. Next step is the approval workflow.\n\nWilliam"),
    ("2025-09-11 15:40", "Hello team,\n\nVendor Payment Automation: the approval workflow is configured (two approvers above 10,000). "
     "640 of 1,200 vendors are confirmed. Owen, thanks for chasing the logistics vendors.\n\nWilliam"),
    ("2025-09-25 13:55", "Hi Owen, Grace, David, Deborah,\n\nVendor Payment Automation: 905 of 1,200 vendors confirmed. The bank certified our payment file on Tuesday. "
     "Open: the remittance advice layout, Grace has the draft.\n\nWilliam"),
    ("2025-10-09 16:10", "Hello team,\n\nVendor Payment Automation: 1,032 of 1,200 vendors confirmed. The remittance advice layout is final. "
     "A first test run with 20 real payments is planned for 22 October.\n\nWilliam"),
]

EXPENSE_ROUNDS = [
    ("2025-08-29 08:50", "Dear all,\n\nExpense System Migration: the contract with the new provider is signed and the project team is complete. "
     "Cost centre mapping starts next week; go-live stays planned for 3 November.\n\nGeorge"),
    ("2025-09-12 09:35", "Dear all,\n\nExpense System Migration: the cost centre mapping is done for 7 of 9 departments. "
     "Training dates for approvers go out before the end of the month.\n\nGeorge"),
    ("2025-09-26 08:42", "Hello all,\n\nExpense System Migration: all 9 departments are mapped. The test migration of last year's claims ran with 14 errors, all in mileage claims; "
     "the provider is fixing them. Training for approvers: 7 and 9 October.\n\nGeorge"),
    ("2025-10-10 09:05", "Dear all,\n\nExpense System Migration: the second test migration ran clean. 96 of 180 approvers are trained, two more sessions follow. "
     "Go-live on 3 November holds.\n\nGeorge"),
]


def apply(w):
    m = w.mail

    # ---- 1. The history: what the Finance team sent in the last two months ----
    # The weekly round on the Procurement Card Rollout (David Washington, seven people).
    for sent, body in CARD_ROUNDS:
        m.add_mail("Procurement Card Rollout | Status", body, DAVID, CARDS, sent=sent, read=True, importance="high")
    # The fortnightly round on Vendor Payment Automation (William Fernandez, four people).
    for sent, body in VENDOR_ROUNDS:
        m.add_mail("Vendor Payment Automation | Status", body, WILLIAM, VENDOR, sent=sent, read=True, importance="normal")
    # The fortnightly round on the Expense System Migration (George Nelson, eleven people).
    for sent, body in EXPENSE_ROUNDS:
        m.add_mail("Expense System Migration | Status", body, GEORGE, EXPENSE, sent=sent, read=True, importance="high")

    # Other mails of the Finance team to many people.
    m.add_mail("New approval limits for purchase orders from 1 September",
               "Dear all,\n\nfrom 1 September purchase orders up to 5,000 need one approver, and everything above needs two. "
               "The form in the purchasing tool changes on the same day. Nothing changes for orders that are already approved.\n\nGeorge",
               GEORGE, [ME] + [addr(n) for n in ("Lucas Ward", "Cameron Bryant", "Matthew Kelly", "Amelia Levy", "Joseph Moore", "Mark Alexander",
                                                 "Ella Rodriguez", "Thomas Mitchell", "Elizabeth Foster", "Grace Allen", "Richard Bennett")],
               sent="2025-08-21 11:20", read=True, importance="high")
    m.add_mail("Finance office hours move to Wednesdays",
               "Hi all,\n\nfrom October our open office hours are on Wednesdays, 14:00 to 15:00, instead of Mondays. Same room, same link. "
               "Bring your questions on budgets, purchase orders and invoices.\n\nWilliam",
               WILLIAM, [ME] + [addr(n) for n in ("Richard Bennett", "Michelle Garcia", "Owen Walker", "Caleb Cooper", "Olivia Anderson", "Jackson Carter")],
               sent="2025-09-24 10:15", read=True, importance="high")
    m.add_mail("Q4 budget submissions: template and dates",
               "Hello all,\n\nthe template for the Q4 budget submissions is in the Finance folder. Please send your numbers by 24 October; "
               "we go through them with each of you in the week after.\n\nDavid",
               DAVID, [ME] + [addr(n) for n in ("Richard Bennett", "Michelle Garcia", "Lucas Ward", "Cameron Bryant", "Matthew Kelly", "Joseph Moore",
                                                "Ella Rodriguez", "Mark Alexander")],
               sent="2025-09-30 15:30", read=True, importance="high")
    m.add_mail("New cost centre codes for Q4",
               "Hi all,\n\nthe cost centre codes for Q4 are on the Finance page. Two codes are new (4410 Product Analytics, 4420 Product Research); "
               "the old 4400 stays valid until the end of the year.\n\nWilliam",
               WILLIAM, [ME] + [addr(n) for n in ("Richard Bennett", "Michelle Garcia", "Lisa Lewis", "Evelyn Bailey", "Emily Bailey")],
               sent="2025-10-08 14:05", read=True, importance="high")

    # Mails of the Finance team to a few people.
    m.add_mail("Invoice drafts: a look before Thursday?",
               "Hi William, Deborah, Logan, Caleb, Lucas,\n\ncould you look at the three invoice drafts before Thursday? I only need to know whether the plan names "
               "and the usage lines read the way customers will expect them.\n\nDavid",
               DAVID, [WILLIAM, ME, addr("Logan Foster"), addr("Caleb Cooper"), addr("Lucas Ward")],
               sent="2025-09-10 16:25", read=True, importance="normal")
    m.add_mail("Cost centre for the analytics licences",
               "Hi Deborah, Evelyn,\n\nthe renewal for the analytics licences came in at 18,400. Should it go to Product Analytics or be split with Engineering as last year?\n\nWilliam",
               WILLIAM, [ME, addr("Evelyn Bailey")], sent="2025-09-17 09:05", read=True, importance="normal")
    m.add_mail("Plan names on the invoice",
               "Hi Deborah,\n\none question on SmartBudget: do the three plans keep the working names Starter, Team and Enterprise on the invoice, or does Marketing rename them before launch?\n\nDavid",
               DAVID, [ME], sent="2025-10-01 13:40", read=True, importance="normal")
    m.add_mail("Board deck: product slide",
               "Hi Deborah, Richard, Michelle,\n\nI need one slide on the product roadmap for the board deck by the 20th. Last quarter's layout is fine.\n\nGeorge",
               GEORGE, [ME, addr("Richard Bennett"), addr("Michelle Garcia")], sent="2025-10-06 17:15", read=True, importance="normal")
    m.add_mail("Budget line for the research panel",
               "Hi Deborah, Emily,\n\nthe research panel is not in your Q3 numbers, but two invoices for it arrived. Is it a new budget line, or does it belong to user research?\n\nGeorge",
               GEORGE, [ME, addr("Emily Bailey")], sent="2025-09-03 11:50", read=True, importance="normal")

    # ---- 2. What the request needs: David's mail of Monday evening ----
    request = m.add_mail(
        "Could you send tomorrow's SmartBudget billing update for me?",
        "Hi Deborah,\n\n"
        "I am out from tomorrow until Thursday (audit preparation off site, no laptop). At the steering meeting I promised that Finance starts "
        "reporting on SmartBudget Billing Readiness this Tuesday, and I do not want the first status mail of the project to slip this close to launch. "
        "You know the project as well as I do: could you send it from your account tomorrow? It is our Finance status mail on the project all the same, "
        "only that it comes from you this once.\n\n"
        "What goes in:\n"
        "- Invoice templates: approved by Legal on Friday; all 3 plan tiers are set up in the billing system.\n"
        "- Tax configuration: 4 of 6 regions tested; the remaining two (Brazil and India) are scheduled for Thursday 16 October.\n"
        "- Revenue recognition: the rule is signed off by the auditors, no open points.\n"
        "- Risk: the usage export from the product still arrives a day late; Engineering has a fix planned for 20 October.\n"
        "- Launch date: please give it as it stands in the SmartBudget launch messaging thread that Evelyn started this morning, "
        "so that everybody plans with the same date.\n\n"
        "Who gets it: George and William from our side, Cameron Bryant, Caleb Cooper and Matthew Kelly, and Evelyn and the other two people "
        "she has on that thread; they should see the billing side before they finalise the wording.\n\n"
        "Thanks a lot,\nDavid",
        DAVID, [ME], sent="2025-10-13 17:42", importance="normal")
    return {"request": request}
