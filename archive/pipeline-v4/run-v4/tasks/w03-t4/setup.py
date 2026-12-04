"""w03-t4: the mail of Olivia Anderson (HR) about the monthly confirmation of absence records, with one cut-off per department."""

OLIVIA = "olivia.anderson@cultivacore.com"


def apply(w):
    to = [w.me["email"], "jackson.carter@cultivacore.com", "ethan.murphy@cultivacore.com",
          "caleb.cooper@cultivacore.com", "matthew.taylor@cultivacore.com", "jacob.levy@cultivacore.com",
          "david.washington@cultivacore.com", "lucas.wilson@cultivacore.com"]
    request = w.mail.add_mail(
        "Absence records: monthly confirmation from October",
        "Hi all,\n\n"
        "from this month on, payroll takes leave and sick days straight from the HR portal. For that the records "
        "have to be right, so everybody confirms their own absence record in the portal once a month. It takes "
        "about five minutes: check the days, correct what is wrong, press Confirm.\n\n"
        "To keep the load on the portal even, each department has its own cut-off. For October:\n\n"
        "- Engineering and Operations: Thursday 16 October, 17:00\n"
        "- Product and Marketing: Monday 20 October, 17:00\n"
        "- Sales, Customer Service and Finance: Tuesday 21 October, 17:00\n\n"
        "After October it is the same date every month for your department (the 16th, the 20th or the 21st), "
        "until further notice. A record that is not confirmed by the cut-off goes to payroll as it stands.\n\n"
        "Thanks,\nOlivia\n\nOlivia Anderson\nHR Manager",
        sender=OLIVIA, to=to, cc=["caleb.murphy@cultivacore.com"], sent="2025-10-13 11:25")
    return {"request": request}
