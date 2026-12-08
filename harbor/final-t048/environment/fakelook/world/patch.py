"""The world of t048: the papers that the Operations team sends by mail, documents of other teams and of Deborah's own
Product work, and the visit of Retail Solutions Inc to the head office on 21 October."""

ME = "deborah.hamilton@cultivacore.com"
GRACE = "grace.watson@cultivacore.com"
OWEN = "owen.walker@cultivacore.com"
ISAAC = "isaac.white@cultivacore.com"
ELLA = "ella.rodriguez@cultivacore.com"
LOGAN = "logan.foster@cultivacore.com"
JACK = "jack.washington@cultivacore.com"
DANIEL = "daniel.hall@cultivacore.com"


def outside(w, name, address, subject, body, sent):
    """A mail of a person outside the company to Deborah, read, in her Inbox."""
    return w.mail.add_mail(subject, body, address, ME, sent=sent, read=True, sender_name=name, from_name=name)


def apply(w):
    # ---- 1. The history ------------------------------------------------------------------------
    # Papers that the Operations team sent round.
    o1 = w.mail.add_mail(
        "Third floor move: plan and desks",
        "Hi Deborah,\n\nthe move of Product to the third floor is on 26 July. The plan of the floor and the list of who sits where "
        "are attached. Please check the desks of your people by Friday.\n\nOwen",
        OWEN, ME, sent="2025-07-09 10:42", read=True,
        attachments=[("Floor_Plan_Level3_20250709.pdf", "Level 3: east wing Product (desks 3.01-3.14), west wing Design. Kitchen and two phone booths in the middle."),
                     "Desk_Allocation_20250709.xlsx"])
    o2 = w.mail.add_mail(
        "Laptops and screens of Product: please confirm",
        "Hello Deborah,\n\nfor the yearly check I listed the laptops, screens and phones that are booked on Product. "
        "Could you confirm the list or tell me what is missing?\n\nThanks,\nIsaac",
        ISAAC, ME, sent="2025-08-14 14:05", read=True,
        attachments=[("Equipment_Inventory_Product_20250814.txt", "14 laptops, 19 screens, 6 test phones (2 Android, 4 iOS), 1 conference camera.")])
    o3 = w.mail.add_mail(
        "Facilities in the fourth quarter",
        "Hello all,\n\nthe opening hours of the building over the holidays and the people to call for the building are attached. "
        "Please pass them on to your teams.\n\nElla",
        ELLA, [ME, "caleb.cooper@cultivacore.com", "jackson.carter@cultivacore.com", "matthew.taylor@cultivacore.com"],
        sent="2025-09-03 08:37", read=True,
        attachments=["Facilities_Opening_Hours_Q4_20250903.pdf",
                     ("Facilities_Contacts_20250903.txt", "Reception: ext. 100. Security desk: ext. 155. Building manager: Grace Watson.")])
    o4 = w.mail.add_mail(
        "Sending hardware out of the house",
        "Hi Deborah,\n\nyou asked how test devices go to customers. Our rules for courier and freight are attached; anything above "
        "USD 1,000 goes insured.\n\nLogan",
        LOGAN, ME, sent="2025-09-23 16:18", read=True,
        attachments=[("Shipping_Guidelines_20250923.pdf", "Book the courier through Operations two days ahead. Pack in the grey boxes. Insure above USD 1,000.")])
    o5 = w.mail.add_mail(
        "Meeting rooms: what changes from 13 October",
        "Hi everyone,\n\nfrom 13 October the large rooms can be booked for at most two hours and need a cost centre. "
        "The details are in the attached page.\n\nJack",
        JACK, [ME, "lisa.lewis@cultivacore.com", "donna.ford@cultivacore.com"], sent="2025-10-08 11:26", read=True,
        attachments=["Room_Booking_Changes_20251008.html"])

    # Deborah passes papers of Operations on to people outside the company.
    m = outside(w, "Jane Williams", "jane.williams@adobe.com", "Sending the test devices back",
                "Dear Deborah,\n\nour study with your test devices ended last week. How do we send the six phones back to you, "
                "and who pays for it?\n\nKind regards,\nJane Williams\nBusiness Development Manager, Strategic Consulting Group",
                "2025-08-19 15:51")
    d1 = w.mail.add_mail(
        "Re: Sending the test devices back",
        "Dear Jane,\n\nthank you for the study. Our Operations team made out the instructions for the return, they are attached; "
        "Logan Foster there books the courier and we pay for it.\n\nDeborah",
        ME, "jane.williams@adobe.com", sent="2025-08-20 09:12", reply_to=m,
        attachments=[("Return_Shipping_Instructions_20250820.pdf", "Pack the six phones in the box they came in. Courier pickup booked by CultivaCore Operations. No cost to you.")])
    m = outside(w, "William Gonzalez", "william.gonzalez@adobe.com", "Delivery of the demo kiosks",
                "Hello Deborah,\n\nwe are ready to deliver the four demo kiosks for your pilot. When can our truck come, and to which door?"
                "\n\nBest regards,\nWilliam Gonzalez\nClient Success Manager, Professional Services LLC",
                "2025-09-24 13:30")
    d2 = w.mail.add_mail(
        "Re: Delivery of the demo kiosks",
        "Hello William,\n\nDaniel Hall of our Operations team worked out the delivery slots and the door, see the attached schedule.\n\nDeborah",
        ME, "william.gonzalez@adobe.com", sent="2025-09-25 10:47", reply_to=m,
        attachments=[("Kiosk_Delivery_Schedule_20250925.xlsx", "Goods door B, Monday to Thursday, 7:00-10:00. Two kiosks per slot. Contact on site: Daniel Hall.")])

    # Documents of other teams, and Deborah's own documents for Product.
    p1 = w.mail.add_mail(
        "Release notes August, draft",
        "Hi Deborah,\n\nthe draft of the release notes for August is attached, eleven items so far.\n\nLisa",
        "lisa.lewis@cultivacore.com", ME, sent="2025-07-22 11:36", read=True,
        attachments=[("Release_Notes_August.txt", "1. Export to CSV. 2. Saved filters. 3. New onboarding checklist.")])
    p2 = w.mail.add_mail(
        "Roadmap review: notes and priorities",
        "Hi both,\n\nmy notes of yesterday's roadmap review and the priority table as we left it are attached. "
        "Shout if I got something wrong.\n\nDeborah",
        ME, ["lisa.lewis@cultivacore.com", "emily.bailey@cultivacore.com"], sent="2025-08-12 17:02",
        attachments=[("Roadmap_Review_Notes.txt", "Offline sync moves to Q1. Admin portal stays first."), "Feature_Priorities.xlsx"])
    p3 = w.mail.add_mail(
        "Budget round 2026: calendar",
        "All,\n\nthe budget round for 2026 starts on 1 September. The calendar is attached; the dates are fixed.\n\nGeorge",
        "george.nelson@cultivacore.com", [ME, "caleb.cooper@cultivacore.com", "donna.ford@cultivacore.com"],
        sent="2025-08-27 08:05", read=True,
        attachments=["Budget_Calendar_2026.pdf"])
    p4 = w.mail.add_mail(
        "Retro of sprint 41",
        "Hi all,\n\nthe write-up of the sprint 41 retro is attached. Two actions are with Product.\n\nDonna",
        "donna.ford@cultivacore.com", [ME, "lisa.lewis@cultivacore.com", "lucas.ward@cultivacore.com"], sent="2025-09-11 15:19", read=True,
        attachments=["Sprint_Retro_Writeup.pdf"])
    p5 = w.mail.add_mail(
        "Launch messaging, second draft",
        "Hi Deborah,\n\nsecond draft of the launch messaging attached, with the campaign dates. Comments by Tuesday would be great.\n\nCaleb",
        "caleb.cooper@cultivacore.com", ME, sent="2025-09-30 12:44", read=True,
        attachments=["Launch_Messaging_Draft.html", "Launch_Campaign_Dates.xlsx"])
    m = outside(w, "James Gonzalez", "james.gonzalez@consulting.com", "Churn interviews: what do you ask?",
                "Hi Deborah,\n\nwe start recruiting the twelve former customers next week. To brief them we need to know what the "
                "conversation will be about - do you have the guide for the interviews already?\n\nBest regards,\nJames Gonzalez\n"
                "Partnership Manager, Strategic Consulting Group", "2025-10-03 16:21")
    p6 = w.mail.add_mail(
        "Re: Churn interviews: what do you ask?",
        "Hi James,\n\nthe guide is attached, 40 minutes in four blocks. Please do not pass the last block on to the participants.\n\nDeborah",
        ME, "james.gonzalez@consulting.com", sent="2025-10-06 09:12", reply_to=m,
        attachments=[("Churn_Interview_Guide.pdf", "Block 1: how they used the product. Block 2: the moment they decided to leave. "
                      "Block 3: what they use now. Block 4: what would bring them back.")])

    # ---- 2. What the request needs ---------------------------------------------------------------
    request = w.mail.add_mail(
        "Retail Solutions at the head office on 21 October",
        "Hi Deborah,\n\nthe people of Retail Solutions come to the head office for your workshop on Tuesday, 21 October. "
        "This is what they need to know for the day:\n\n"
        "- Reception on the ground floor from 9:15; a badge is ready for each of them, they need a photo ID.\n"
        "- Visitor parking on level P2, spaces 40 to 46; the gate opens with the code 4471, on that day only.\n"
        "- The workshop is in the room Harbour on the third floor; guest Wi-Fi CC-Guest, the password is at reception.\n"
        "- Lunch at 12:30 in the third floor kitchen; visitors leave the building by 17:30.\n\n"
        "You are their host and Jessica Hernandez, their partnership manager, deals with you, so could you send this to her? "
        "It is a sheet of Operations, so she should get it as a document that she can pass on to her people, not as text in a mail. "
        "I am at the warehouse until Thursday.\n\nThanks,\nGrace",
        GRACE, ME, sent="2025-10-13 15:08", read=True)
    return {"request": request, "o1": o1, "o2": o2, "o3": o3, "o4": o4, "o5": o5, "d1": d1, "d2": d2,
            "p1": p1, "p2": p2, "p3": p3, "p4": p4, "p5": p5, "p6": p6}
