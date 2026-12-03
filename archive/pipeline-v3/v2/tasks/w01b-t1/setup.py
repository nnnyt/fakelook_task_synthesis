BODY = """Hi Deborah,

Could you set up the Engineering Sync for next Tuesday, 21 October? It is 30 minutes, and any time between 13:00 and 15:00 UTC works for us. Please invite Jackson Carter, Amelia Brown and Karen Robinson.

Afterwards please send the three of them the agenda for it. Two items:
1. Release branch cut: who owns which fix.
2. On-call rota for the next two weeks.

Thanks,
Donna"""


def apply(w):
    w.add_mail("donna.ford@cultivacore.com", "Engineering Sync next Tuesday + agenda", BODY, "2025-10-13 15:20",
               to=["deborah.hamilton@cultivacore.com"], folder="Inbox", read=False)
