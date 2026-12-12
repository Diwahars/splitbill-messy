from decimal import Decimal, InvalidOperation


def to_paise(amount):
    try:
        return int((Decimal(str(amount).strip()) * 100).to_integral_value())
    except (InvalidOperation, ValueError):
        raise ValueError("amount")


def split_paise(total, count):
    """Split into whole rupees; each leftover rupee goes to the earliest names.
    Any sub-rupee paise go to the first name."""
    rupees, paise = divmod(total, 100)
    base, extra = divmod(rupees, count)
    shares = [(base + (1 if i < extra else 0)) * 100 for i in range(count)]
    shares[0] += paise
    return shares


def balances_for(expenses, members):
    balances = {member: 0 for member in members}
    for expense in expenses:
        total = to_paise(expense["amount"])
        participants = expense["participants"] or list(members)
        payer = expense["payer"]
        balances[payer] = balances.get(payer, 0) + total
        for person, share in zip(participants, split_paise(total, len(participants))):
            balances[person] = balances.get(person, 0) - share
    return balances


def settle(expenses, members):
    balances = balances_for(expenses, members)
    debtors = sorted((-v, name) for name, v in balances.items() if v < 0)
    creditors = sorted((v, name) for name, v in balances.items() if v > 0)
    transfers = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        owed, debtor = debtors[i]
        due, creditor = creditors[j]
        paid = min(owed, due)
        transfers.append(
            {"from": debtor, "to": creditor, "amount": f"{paid // 100}.{paid % 100:02d}"}
        )
        owed -= paid
        due -= paid
        debtors[i] = (owed, debtor)
        creditors[j] = (due, creditor)
        if owed == 0:
            i += 1
        if due == 0:
            j += 1
    return transfers
