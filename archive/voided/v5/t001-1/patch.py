"""The world of t001: the Finance team's mails in Deborah's mailbox, and David Washington's request."""

ME = "deborah.hamilton@cultivacore.com"
DAVID = "david.washington@cultivacore.com"
GEORGE = "george.nelson@cultivacore.com"
WILLIAM = "william.fernandez@cultivacore.com"


def addr(name):
    return name.lower().replace(" ", ".") + "@cultivacore.com"


# The stakeholders of the three Finance projects (all of them people of the base data).
BILLING = [ME, GEORGE, WILLIAM] + [addr(n) for n in ("Cameron Bryant", "Matthew Kelly", "Logan Foster", "Caleb Cooper", "Lucas Ward")]
VENDOR = [ME, DAVID, addr("Owen Walker"), addr("Grace Watson")]
EXPENSE = [ME, DAVID, WILLIAM] + [addr(n) for n in ("Olivia Anderson", "Lucas Ward", "Cameron Bryant", "Matthew Kelly", "Amelia Levy",
                                                    "Joseph Moore", "Mark Alexander", "Ella Rodriguez")]

BILLING_ROUNDS = [
    ("2025-09-02 09:12", "Hi all,\n\nfirst round on SmartBudget Billing Readiness: the Finance work that has to be finished before SmartBudget can be sold.\n\n"
     "- Scope agreed with Product: invoice templates, tax configuration for 6 regions, the revenue recognition rule and the usage export from the product.\n"
     "- Pricing: the proposal for 3 plan tiers is with George for sign-off.\n"
     "- Next: kick-off with Legal on the invoice wording on Thursday.\n\nNo risks so far.\n\nDavid"),
    ("2025-09-09 10:31", "Hello all,\n\nwhere SmartBudget Billing Readiness stands this week:\n\n"
     "- Pricing: the 3 plan tiers are signed off.\n"
     "- Invoice templates: first drafts are with Legal.\n"
     "- Tax configuration: the provider confirmed that all 6 regions are supported; testing starts next week.\n"
     "- Revenue recognition: I am drafting the rule with William.\n\nNothing blocked.\n\nDavid"),
    ("2025-09-16 09:47", "Hi all,\n\nthis week on SmartBudget Billing Readiness:\n\n"
     "- Invoice templates: Legal sent comments, a second draft follows.\n"
     "- Tax configuration: 1 of 6 regions tested (UK).\n"
     "- Revenue recognition: the draft rule went to the auditors.\n"
     "- Launch target is 18 October, unchanged.\n\nDavid"),
    ("2025-09-23 11:05", "Hi all,\n\nSmartBudget Billing Readiness, week four:\n\n"
     "- Tax configuration: 2 of 6 regions tested (UK, US).\n"
     "- Usage export: the first file from the product arrived; the format is fine, but it comes a day late.\n"
     "- Invoice templates: second draft is with Legal.\n"
     "- Revenue recognition: waiting for the auditors.\n\nDavid"),
    ("2025-09-30 09:20", "Hello all,\n\nSmartBudget Billing Readiness this week:\n\n"
     "- Tax configuration: 3 of 6 regions tested (UK, US, Canada).\n"
     "- Revenue recognition: the auditors came back with two questions, both answered.\n"
     "- Invoice templates: still with Legal, approval expected next week.\n"
     "- Usage export: still a day late; raised with Engineering.\n\nDavid"),
    ("2025-10-07 10:02", "Hi all,\n\nSmartBudget Billing Readiness this week:\n\n"
     "- Tax configuration: 3 of 6 regions tested, Germany is in progress.\n"
     "- Invoice templates: Legal promised the approval for Friday.\n"
     "- Revenue recognition: one open point with the auditors.\n"
     "- Launch date: Product is re-planning it and the 18th will not hold. The new date follows in the next round.\n\nDavid"),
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
    # The weekly round on SmartBudget Billing Readiness (David Washington, eight people).
    for sent, body in BILLING_ROUNDS:
        m.add_mail("SmartBudget Billing Readiness | Status", body, DAVID, BILLING, sent=sent, read=True, importance="high")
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
               sent="2025-09-29 15:30", read=True, importance="high")
    m.add_mail("New cost centre codes for Q4",
               "Hi all,\n\nthe cost centre codes for Q4 are attached to the Finance page. Two codes are new (4410 Product Analytics, 4420 Product Research); "
               "the old 4400 stays valid until the end of the year.\n\nDavid",
               DAVID, [ME] + [addr(n) for n in ("Richard Bennett", "Michelle Garcia", "Lisa Lewis", "Evelyn Bailey", "Emily Bailey")],
               sent="2025-10-08 14:05", read=True, importance="high")

    # Mails of the Finance team to a few people.
    m.add_mail("Invoice template review on Thursday",
               "Hi William, Deborah, Logan, Caleb, Lucas,\n\ncould you look at the three invoice drafts before Thursday? I only need to know whether the plan names "
               "and the usage lines read the way customers will expect them.\n\nDavid",
               DAVID, [WILLIAM, ME, addr("Logan Foster"), addr("Caleb Cooper"), addr("Lucas Ward")],
               sent="2025-09-10 16:25", read=True, importance="normal")
    m.add_mail("Cost centre for the analytics licences",
               "Hi Deborah, Evelyn,\n\nthe renewal for the analytics licences came in at 18,400. Should it go to Product Analytics or be split with Engineering as last year?\n\nWilliam",
               WILLIAM, [ME, addr("Evelyn Bailey")], sent="2025-09-17 09:05", read=True, importance="normal")
    m.add_mail("SmartBudget plan names on the invoice",
               "Hi Deborah,\n\none question on SmartBudget: do the three plans keep the working names Starter, Team and Enterprise on the invoice, or does Marketing rename them before launch?\n\nDavid",
               DAVID, [ME], sent="2025-10-01 13:40", read=True, importance="normal")
    m.add_mail("Board deck: product slide",
               "Hi Deborah, Richard, Michelle,\n\nI need one slide on the product roadmap for the board deck by the 20th. Last quarter's layout is fine.\n\nGeorge",
               GEORGE, [ME, addr("Richard Bennett"), addr("Michelle Garcia")], sent="2025-10-06 17:15", read=True, importance="normal")

    # ---- 2. What the request needs: David's mail of Monday evening ----
    request = m.add_mail(
        "Can you cover Tuesday's SmartBudget billing round for me?",
        "Hi Deborah,\n\n"
        "I am out from tomorrow until Thursday (audit preparation off site, no laptop), so I cannot send this week's status mail for "
        "SmartBudget Billing Readiness. You know the project as well as I do: could you send it from your account tomorrow, so that the round "
        "is not skipped this close to launch?\n\n"
        "What goes in:\n"
        "- Invoice templates: approved by Legal on Friday; all 3 plan tiers are set up in the billing system.\n"
        "- Tax configuration: 4 of 6 regions tested; the remaining two (Brazil and India) are scheduled for Thursday 16 October.\n"
        "- Revenue recognition: the rule is signed off by the auditors, no open points.\n"
        "- Risk: the usage export from the product still arrives a day late; Engineering has a fix planned for 20 October.\n"
        "- Launch date: I promised the new one for this round. Please give it as it stands in the SmartBudget launch messaging thread "
        "that Evelyn started this morning, so that nobody keeps quoting the old one.\n\n"
        "Who gets it: the same people as my last round. Please add the other three people on that thread of Evelyn's as well; "
        "they should see the billing side before they finalise the wording.\n\n"
        "Thanks a lot,\nDavid",
        DAVID, [ME], sent="2025-10-13 17:42", importance="normal")
    return {"request": request}
