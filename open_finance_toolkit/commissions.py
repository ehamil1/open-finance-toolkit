"""Flat-rate sales commissions using explicit percentages and signed sales."""
from collections import defaultdict
from decimal import Decimal
from .money import money, decimal_value, format_money

DETAIL_HEADERS = ["sale_id", "representative", "sale_amount", "rate_percent", "commission"]
SUMMARY_HEADERS = ["representative", "transaction_count", "net_sales", "total_commission"]


def calculate_commissions(rows):
    """Return transaction detail and representative summary; round per transaction."""
    seen, detail = set(), []
    totals = defaultdict(lambda: [0, Decimal("0"), Decimal("0")])
    for i, row in enumerate(rows, 2):
        sale_id, rep = row["sale_id"].strip(), row["representative"].strip()
        if not sale_id or not rep:
            raise ValueError(f"Row {i}: sale_id and representative are required.")
        if sale_id in seen:
            raise ValueError(f"Row {i}: duplicate sale_id {sale_id!r}.")
        seen.add(sale_id)
        amount = money(row["sale_amount"], f"Row {i} sale_amount")
        rate = decimal_value(row["rate_percent"], f"Row {i} rate_percent")
        if not 0 <= rate <= 100:
            raise ValueError(f"Row {i}: rate_percent must be between 0 and 100.")
        commission = money(amount * rate / 100, f"Row {i} commission")
        detail.append(dict(sale_id=sale_id, representative=rep, sale_amount=format_money(amount),
                           rate_percent=str(rate), commission=format_money(commission)))
        t = totals[rep]
        t[0] += 1
        t[1] += amount
        t[2] += commission
    summary = [dict(representative=rep, transaction_count=t[0], net_sales=format_money(t[1]),
                    total_commission=format_money(t[2])) for rep, t in sorted(totals.items())]
    return detail, summary
