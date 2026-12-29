"""Command-line entry point for all toolkit workflows."""
import argparse
from collections import Counter
from pathlib import Path
import sys
from .tables import read_table, write_table, require_columns
from . import reconcile, commissions, close


def _read(path, required, sheet=None):
    headers, rows = read_table(path, sheet)
    require_columns(headers, required)
    return headers, rows


def _distinct(*paths):
    resolved = [Path(p).resolve() for p in paths]
    if len(resolved) != len(set(resolved)):
        raise ValueError("Input and output paths must be different.")


def parser():
    p = argparse.ArgumentParser(prog="open-finance", description="Local accounting utilities")
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("reconcile", help="Compare bank and ledger records by reference")
    r.add_argument("bank"); r.add_argument("ledger"); r.add_argument("output")
    r.add_argument("--bank-sheet"); r.add_argument("--ledger-sheet")
    c = sub.add_parser("commissions", help="Calculate flat-rate sales commissions")
    c.add_argument("sales"); c.add_argument("detail"); c.add_argument("summary")
    c.add_argument("--sheet")
    v = sub.add_parser("convert", help="Convert between CSV and XLSX")
    v.add_argument("input"); v.add_argument("output"); v.add_argument("--sheet")
    for x in (r, c, v):
        x.add_argument("--force", action="store_true", help="Replace existing output")
    cl = sub.add_parser("close", help="Manage a month-end checklist")
    cs = cl.add_subparsers(dest="action", required=True)
    i = cs.add_parser("init"); i.add_argument("period"); i.add_argument("file")
    i.add_argument("--force", action="store_true")
    s = cs.add_parser("status"); s.add_argument("file")
    for action in ("complete", "reopen"):
        a = cs.add_parser(action); a.add_argument("file"); a.add_argument("task_id")
    return p


def main(argv=None):
    p = parser()
    args = p.parse_args(argv)
    try:
        if args.command == "reconcile":
            _distinct(args.bank, args.ledger, args.output)
            _, bank = _read(args.bank, ["reference", "amount"], args.bank_sheet)
            _, ledger = _read(args.ledger, ["reference", "amount"], args.ledger_sheet)
            rows = reconcile.reconcile(bank, ledger)
            write_table(args.output, reconcile.HEADERS, rows, overwrite=args.force)
            print("Reconciliation:", dict(Counter(r["status"] for r in rows)))
            print("Report:", args.output)
        elif args.command == "commissions":
            _distinct(args.sales, args.detail, args.summary)
            _, rows = _read(args.sales, ["sale_id", "representative", "sale_amount", "rate_percent"], args.sheet)
            detail, summary = commissions.calculate_commissions(rows)
            for path in (args.detail, args.summary):
                if Path(path).suffix.lower() not in (".xlsx", ".csv"):
                    raise ValueError(f"Unsupported output: {path}")
                if Path(path).exists() and not args.force:
                    raise FileExistsError(f"Output already exists: {path}. Use --force to replace it.")
            write_table(args.detail, commissions.DETAIL_HEADERS, detail, overwrite=args.force)
            write_table(args.summary, commissions.SUMMARY_HEADERS, summary, overwrite=args.force)
            print(f"Processed {len(detail)} transactions across {len(summary)} representatives.")
        elif args.command == "convert":
            _distinct(args.input, args.output)
            headers, rows = read_table(args.input, args.sheet)
            write_table(args.output, headers, rows, overwrite=args.force)
            print(f"Converted {len(rows)} rows to {args.output}")
        elif args.command == "close":
            if args.action == "init":
                rows = close.new_checklist(args.period)
                write_table(args.file, close.HEADERS, rows, overwrite=args.force)
            else:
                headers, rows = _read(args.file, close.HEADERS)
                if args.action in ("complete", "reopen"):
                    rows = close.change_status(rows, args.task_id, args.action == "complete")
                    write_table(args.file, headers, rows, overwrite=True)
                for r in rows:
                    print(f'{r["task_id"]} [{r["status"]}] {r["task"]} ({r["owner"]})')
            done, total = close.progress(rows)
            print(f"Close progress: {done}/{total} tasks complete")
    except (ValueError, OSError, ImportError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0
