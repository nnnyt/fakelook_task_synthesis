"""w03-t2: the one-off task that has to become a routine, and the mail that asks for it."""


def apply(w):
    # A one-off task without a due date on a running project list: no reminder, no category
    # (the history's way for a task that does not repeat).
    task = w.todo.add_task(
        "Check beta ingestion errors",
        list="Q4-25 Usage analytics beta",
        created="2025-10-10 15:10",
        body="One look before the second invite wave goes out.",
    )
    request = w.mail.add_mail(
        "Ingestion errors in the analytics beta",
        "Hi Deborah,\n\n"
        "the ingestion job of the usage analytics beta dropped events twice last week, on Tuesday "
        "and again on Friday, and both times we only heard of it from a beta customer. I saw that "
        "you planned a single look at the ingestion error report before the second invite wave. "
        "One look will not catch this.\n\n"
        "Could you go through the report every working day, Monday to Friday, for as long as the "
        "beta runs, and ping me when something looks off? It takes two minutes; the report is "
        "the first tab of the beta monitoring board.\n\n"
        "Thanks,\nCameron",
        sender="cameron.wang@cultivacore.com",
        to=["deborah.hamilton@cultivacore.com"],
        sent="2025-10-13 10:40",
    )
    return {"request": request, "task": task}
