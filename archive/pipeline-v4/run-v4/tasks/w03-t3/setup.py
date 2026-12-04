"""w03-t3: the product all-hands moves; two mails of Lucas Wilson, the second corrects the first."""


def apply(w):
    lucas = "lucas.wilson@cultivacore.com"
    product = ["deborah.hamilton@cultivacore.com", "richard.bennett@cultivacore.com", "emily.bailey@cultivacore.com",
               "oliver.baker@cultivacore.com", "michelle.garcia@cultivacore.com"]
    first = w.mail.add_mail(
        "Product all-hands is moving",
        "Hi all,\n\nRichard Wilson is at the customer advisory board on Thursday, so the product all-hands cannot "
        "stay on 16 October. I am moving it to Monday 20 October, same slot, 14:00.\n\n"
        "Presenters: please have your slides ready for the new date.\n\nLucas",
        lucas, product, sent="2025-10-13 10:05", read=True)
    second = w.mail.add_mail(
        "Re: Product all-hands is moving",
        "Hi all,\n\nCorrection: the big room is taken on Monday afternoon. The product all-hands is now on "
        "Tuesday 21 October at 14:00, and that date is final. A new invitation follows from Facilities.\n\n"
        "Deborah, your roadmap part stays first on the agenda.\n\nLucas",
        lucas, product, sent="2025-10-13 16:40", reply_to=first)
    # The task that has to change is one of the world's: 'Prepare slides for product all-hands',
    # on the default list, due 2025-10-16 14:00.
    task = w.one("select t.id from todo_tasks t join todo_task_lists l on l.id = t.listId "
                 "where l.userId = ? and t.title = 'Prepare slides for product all-hands'", w.me["id"])
    return {"request": second, "first": first, "task": task["id"]}
