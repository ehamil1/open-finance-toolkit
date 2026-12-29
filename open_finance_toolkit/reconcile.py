"""Reference-based, one-to-one bank/ledger reconciliation."""
from collections import defaultdict
from .money import money, format_money

HEADERS = ["reference", "status", "bank_count", "ledger_count", "bank_amount",
           "ledger_amount", "difference", "note"]


def reconcile(bank, ledger):
    """Compare signed amounts by exact, trimmed reference; duplicates require review."""
    def group(rows, label):
        out = defaultdict(list)
        for i, row in enumerate(rows, 2):
            ref = row["reference"].strip()
            if not ref:
                raise ValueError(f"{label} row {i}: blank reference.")
            out[ref].append(money(row["amount"], f"{label} row {i} amount"))
        return out

    b, l = group(bank, "Bank"), group(ledger, "Ledger")
    result = []
    for ref in sorted(b.keys() | l.keys()):
        bs, ls = b.get(ref, []), l.get(ref, [])
        bt, lt = sum(bs), sum(ls)
        diff = bt - lt
        if len(bs) > 1 or len(ls) > 1:
            status, note = "duplicate_review", "Multiple rows share this reference; no automatic match."
        elif not bs:
            status, note = "ledger_only", "Missing from bank."
        elif not ls:
            status, note = "bank_only", "Missing from ledger."
        elif diff:
            status, note = "amount_mismatch", "Signed amounts differ."
        else:
            status, note = "matched", "One bank row and one ledger row have equal amounts."
        result.append(dict(reference=ref, status=status, bank_count=len(bs),
                           ledger_count=len(ls), bank_amount=format_money(bt),
                           ledger_amount=format_money(lt), difference=format_money(diff), note=note))
    return result
