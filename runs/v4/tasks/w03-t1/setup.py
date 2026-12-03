"""w03-t1: the two mails of Caleb Murphy (HR) about screening the applications for the Product Manager opening."""

CALEB = "caleb.murphy@cultivacore.com"
SUBJECT = "Product Manager opening - new applications"


def apply(w):
    first = w.mail.add_mail(
        SUBJECT,
        "Hi Deborah,\n\n"
        "the Product Manager opening went live on the careers page this morning. Every application lands in the "
        "hiring portal and waits there for you as the hiring manager: pass it on to the phone screen, or decline.\n\n"
        "Could you go through the new applications once a week? There is no closing date, we keep the posting "
        "open until the role is filled.\n\n"
        "Thanks,\nCaleb",
        sender=CALEB, to=[w.me["email"]], sent="2025-10-09 10:12", read=True)
    request = w.mail.add_mail(
        "Re: " + SUBJECT,
        "Hi Deborah,\n\n"
        "a change after the first days: 31 applications have come in since Thursday, and two strong people have "
        "already taken other offers while they waited for an answer. Once a week is too slow.\n\n"
        "Could you go through the new applications every working day, Monday to Friday, instead? Ten minutes a "
        "day should be enough. Everything else stays as it was: no closing date, we go on until the role is filled.\n\n"
        "Thanks,\nCaleb",
        sender=CALEB, to=[w.me["email"]], sent="2025-10-13 15:20", reply_to=first)
    return {"first": first, "request": request}
