"""World w04: Deborah Hamilton's own ways (scope user).

- answered_request_flag (watch): a request mail to her that she has answered is flagged.
- new_external_contact_reported (team_lead): each outside card she adds is followed by a
  mail 'New contact: <name>' to the lead of her team, Lucas Wilson (VP of Product).
"""

ME = "deborah.hamilton@cultivacore.com"
LEAD = "lucas.wilson@cultivacore.com"

# (sender, sent, subject, body of the request, minutes until her reply, her reply; None = not answered yet)
REQUESTS = [
    # ---- kind "Please approve": a colleague asks her to approve something
    ("gabriel.lopez", "2025-08-20 10:12", "Please approve: usability study budget for the onboarding wizard",
     "Hi Deborah,\n\nThe usability study for the onboarding wizard comes to $4,800 (8 sessions, recruiting included). The breakdown is in the planning sheet. Can you approve the budget so that I can book the panel?\n\nThanks,\nGabriel",
     95, "Hi Gabriel,\n\nApproved at $4,800. Please keep the recruiting part under $1,500 and send me the session dates once the panel is booked.\n\nDeborah"),
    ("lisa.lewis", "2025-09-03 14:30", "Please approve: revised Q4 roadmap for Smart Sync",
     "Hi Deborah,\n\nI moved offline mode to November and pulled the conflict resolver forward, as we discussed on Monday. The revised roadmap is in the Product drive. I need your approval before I send it to Engineering.\n\nLisa",
     1130, "Hi Lisa,\n\nApproved with one change: keep the admin audit log in October, Sales has promised it to two accounts. Everything else can go to Engineering as it is.\n\nDeborah"),
    ("donna.ford", "2025-09-16 09:05", "Please approve: localization vendor quote for the Feedback Dashboard",
     "Hi Deborah,\n\nThe vendor quoted $6,200 for German, French and Japanese, delivery in three weeks. That is 8% over what we planned. Could you approve it, or tell me which language to drop?\n\nBest,\nDonna",
     42, "Hi Donna,\n\nGo ahead with all three languages, the 8% is fine. Ask them to put the three-week delivery into the order.\n\nDeborah"),
    ("madison.gomez", "2025-09-25 11:40", "Please approve: beta invitation list for Guided Navigation",
     "Hi Deborah,\n\nI have put together the list of 40 accounts for the Guided Navigation beta (12 enterprise, 28 mid-market). Could you approve the list before the invitations go out on Monday?\n\nThanks!\nMadison",
     205, "Hi Madison,\n\nApproved, but please take the two accounts with open escalations off the list first (Sales knows which). Then the invitations can go out.\n\nDeborah"),
    ("oliver.baker", "2025-10-02 15:15", "Please approve: pricing position for the Insights add-on",
     "Deborah,\n\nFor the Insights add-on I propose $12 per seat with a floor of 25 seats, no free tier. The reasoning is on page 2 of the pricing memo. I need your approval of this position before Thursday's call with Finance.\n\nOliver",
     1085, "Oliver,\n\nI agree with $12 per seat. I do not approve the floor of 25 yet: show me how many current accounts it would shut out. Take the per-seat price to Finance on Thursday.\n\nDeborah"),
    ("emily.bailey", "2025-10-08 08:50", "Please approve: research panel spend for November",
     "Hi Deborah,\n\nNovember's research panel would cost $3,100: two rounds of ten interviews. That is the same as October. Can I have your approval so that Finance can raise the order?\n\nEmily",
     28, "Hi Emily,\n\nApproved, $3,100 for November. Same cost centre as October.\n\nDeborah"),
    ("richard.bennett", "2025-10-10 09:30", "Please approve: scope cut for the October mobile release",
     "Deborah,\n\nTo hold the date of the October mobile release I want to cut the widget redesign and ship it in November. Bulk edit and the new share sheet stay in. Can you approve the cut today? The team plans on Monday.\n\nRichard",
     64, "Richard,\n\nApproved: the widget redesign moves to November. Bulk edit and the share sheet stay in October, as you propose. Please update the release page.\n\nDeborah"),
    ("james.henderson", "2025-10-13 15:40", "Please approve: launch date change for Autocomplete",
     "Hi Deborah,\n\nQA needs four more days for the Autocomplete regression run. I would like to move the launch from 21 October to 27 October. Do you approve the new date?\n\nThanks,\nJames",
     34, "Hi James,\n\nApproved: 27 October. Please tell Support and Marketing today, and no further slip without talking to me first.\n\nDeborah"),
    ("michelle.garcia", "2025-10-13 19:15", "Please approve: contractor extension for the design sprint",
     "Hi Deborah,\n\nThe design sprint needs our contractor for two more weeks (about $5,000). Could you approve the extension? Her contract ends on Friday.\n\nMichelle",
     None, None),
    # ---- kind "Please review": a colleague asks her to review a document
    ("evelyn.bailey", "2025-08-27 13:20", "Please review: PRD draft for saved filters",
     "Hi Deborah,\n\nThe PRD draft for saved filters is ready for your review. I am least sure about the sharing model in section 4. Comments by Friday would help a lot.\n\nEvelyn",
     1260, "Hi Evelyn,\n\nGood draft. My comments: section 4 should start with private filters only, sharing comes in a second step; the success metric needs a baseline; and please add the migration of the old quick filters. Send me the next version when these are in.\n\nDeborah"),
    ("richard.bennett", "2025-09-10 10:02", "Please review: competitor teardown deck",
     "Deborah,\n\nCould you review the competitor teardown deck before I present it to the leadership group next week? 18 slides, the conclusions are on slide 16.\n\nRichard",
     310, "Richard,\n\nReviewed. Slide 16 claims more than slides 7 to 9 show: either add the retention numbers or soften the conclusion. Slides 11 and 12 can be merged. The rest is fine.\n\nDeborah"),
    ("michelle.garcia", "2025-09-19 16:10", "Please review: release notes for the September mobile update",
     "Hi Deborah,\n\nThe release notes for the September mobile update are in the Product drive. Would you review them before they go to Marketing on Tuesday?\n\nMichelle",
     3980, "Hi Michelle,\n\nTwo things: the offline banner is described as new although it shipped in August, and the known issue with large attachments is missing. With those corrected the notes can go to Marketing.\n\nDeborah"),
    ("gabriel.lopez", "2025-09-30 09:45", "Please review: interview guide for churned accounts",
     "Hi Deborah,\n\nI wrote the interview guide for the churned accounts: 12 questions, about 30 minutes. Can you review it before the first call on Thursday?\n\nThanks,\nGabriel",
     150, "Hi Gabriel,\n\nQuestions 3 and 7 are leading, please rephrase them. Start with what they use now, before you ask why they left. Otherwise the guide is good.\n\nDeborah"),
    ("aria.cooper", "2025-10-07 11:25", "Please review: help-center article on notification settings",
     "Hi Deborah,\n\nThe help-center article on the new notification settings is drafted. Could you review it for accuracy? I am not sure the part about digest mails is right.\n\nBest,\nAria",
     75, "Hi Aria,\n\nThe digest part is wrong: digests are sent daily at 08:00 in the user's time zone, not weekly. The screenshots show the old layout as well. The rest is accurate.\n\nDeborah"),
    ("lisa.lewis", "2025-10-10 14:05", "Please review: OKR scoring sheet for Q3",
     "Hi Deborah,\n\nI scored our Q3 OKRs in the sheet. Before it goes into the quarterly business review, could you review the scores? KR 2.3 is the one I was unsure about.\n\nLisa",
     118, "Hi Lisa,\n\nKR 2.3 is 0.5 and not 0.7: we shipped, but adoption is below the target. KR 1.1 is scored fairly. Please add one line of evidence per score.\n\nDeborah"),
    ("oliver.baker", "2025-10-11 10:20", "Please review: positioning one-pager for the partner webinar",
     "Deborah,\n\nHere is the positioning one-pager for the partner webinar on the 23rd. Could you review it next week?\n\nOliver",
     None, None),
    ("evelyn.bailey", "2025-10-13 14:45", "Please review: support FAQ for the Feedback Widget",
     "Hi Deborah,\n\nSupport asked for an FAQ for the Feedback Widget, my draft has 14 questions. Could you review it today or tomorrow? They want to publish on Wednesday.\n\nEvelyn",
     52, "Hi Evelyn,\n\nReviewed. Question 5 promises an export that does not exist yet, please remove it. Questions 9 and 10 say the same thing. The rest can be published.\n\nDeborah"),
    ("madison.gomez", "2025-10-13 16:20", "Please review: survey questions for the pricing test",
     "Hi Deborah,\n\nThese are the ten survey questions for the pricing test. Could you review them before I hand them to Research?\n\nThanks!\nMadison",
     47, "Hi Madison,\n\nDrop question 4, it gives the price away before question 6 asks for it. Put the willingness-to-pay question on a scale with five steps. Otherwise fine.\n\nDeborah"),
]

# (name, mail address, company, job title, created, what she noted, minutes until the mail, second line of the mail)
CARDS = [
    ("Alejandra Ruiz", "alejandra.ruiz@agrilytics.example", "Agrilytics", "Head of Partnerships", "2025-08-26 15:42",
     "Met at the AgTech Summit, wants a joint webinar.", 4, "We met at the AgTech Summit; she is interested in a joint webinar."),
    ("Hiroshi Tanaka", "h.tanaka@techinnovations.example", "Tech Innovations LLC", "Solutions Architect", "2025-09-04 10:18",
     "Technical counterpart for the sync API pilot.", 6, "He is our technical counterpart for the sync API pilot."),
    ("Bettina Krause", "bettina.krause@nordfeld.example", "Nordfeld Research", "Senior UX Researcher", "2025-09-12 13:05",
     "Runs our interview panel from October.", 3, "Her team runs our interview panel from October."),
    ("Marek Novak", "marek.novak@acmecorp.example", "Acme Corp", "Procurement Lead", "2025-09-18 09:31",
     "Asked for the enterprise price list.", 8, "He asked for the enterprise price list."),
    ("Calvin Osei", "calvin.osei@brightlane.example", "Brightlane Analytics", "Product Director", "2025-09-26 16:50",
     "Beta customer for Guided Navigation.", 5, None),
    ("Sunita Rao", "sunita.rao@healthcaresolutions.example", "Healthcare Solutions", "Program Manager", "2025-10-03 11:14",
     "Owner of the dashboard rollout on their side.", 2, "She owns the dashboard rollout on their side."),
    ("Camille Laurent", "camille.laurent@lingua-nord.example", "Lingua Nord", "Account Manager", "2025-10-09 14:27",
     "Localization vendor for the Feedback Dashboard.", 7, "Lingua Nord does the localization of the Feedback Dashboard."),
]


def apply(w):
    # Kinds "Please approve" and "Please review" (answered_request_flag = watch):
    # a request mail of a colleague to her alone; when she has answered it (the 'Re: ...' in
    # the same conversation), the request mail is flagged. The two she has not answered
    # yet are unread and not flagged.
    for sender, sent, subject, body, wait, reply in REQUESTS:
        answered = reply is not None
        request = w.mail.add_mail(subject, body, f"{sender}@cultivacore.com", [ME], sent=sent, read=answered,
                                  flagStatus="flagged" if answered else "notFlagged")
        if answered:
            w.mail.add_mail("Re: " + subject, reply, ME, [f"{sender}@cultivacore.com"],
                            sent=w.shift(sent, minutes=wait), reply_to=request)

    # Kind "External contact card" (new_external_contact_reported = team_lead):
    # an outside card that she added herself, and a few minutes later her mail
    # 'New contact: <name>' to Lucas Wilson. The card's note ends with the pointer to it.
    for name, address, company, title, created, note, wait, line in CARDS:
        given, surname = name.split(" ", 1)
        w.contacts.add_contact(name, address, owner=ME, created=created, givenName=given, surname=surname,
                               companyName=company, jobTitle=title, department="External",
                               personalNotes=f"{note} Reported to Lucas {created[:10]}")
        text = f"Hi Lucas,\n\nI added {name} to the address book: {title} at {company}."
        if line:
            text += " " + line
        w.mail.add_mail(f"New contact: {name}", text + "\n\nDeborah", ME, [LEAD], sent=w.shift(created, minutes=wait))
