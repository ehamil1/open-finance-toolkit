import csv
import io
from contextlib import redirect_stdout, redirect_stderr
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from open_finance_toolkit import close, commissions, reconcile
from open_finance_toolkit.cli import main
from open_finance_toolkit.tables import read_table, write_table


class ReconciliationTests(unittest.TestCase):
    def test_all_statuses(self):
        bank = [dict(reference=k, amount=v) for k, v in
                [("A", "-15"), ("B", "8"), ("C", "10"), ("D", "1"), ("D", "2")]]
        ledger = [dict(reference=k, amount=v) for k, v in
                  [("A", "-15"), ("B", "7"), ("D", "3"), ("E", "9")]]
        by_id = {r["reference"]: r for r in reconcile.reconcile(bank, ledger)}
        self.assertEqual(by_id["A"]["status"], "matched")
        self.assertEqual(by_id["B"]["difference"], "1.00")
        self.assertEqual(by_id["B"]["status"], "amount_mismatch")
        self.assertEqual(by_id["C"]["status"], "bank_only")
        self.assertEqual(by_id["D"]["status"], "duplicate_review")
        self.assertEqual(by_id["D"]["difference"], "0.00")
        self.assertEqual(by_id["E"]["status"], "ledger_only")
        self.assertEqual(by_id["E"]["difference"], "-9.00")

    def test_invalid_amount(self):
        with self.assertRaises(ValueError):
            reconcile.reconcile([dict(reference="A", amount="NaN")], [])

    def test_blank_reference(self):
        with self.assertRaises(ValueError):
            reconcile.reconcile([dict(reference="", amount="1")], [])


class CommissionTests(unittest.TestCase):
    def test_rounding_and_refund(self):
        rows = [dict(sale_id="1", representative="A", sale_amount="10.10", rate_percent="5"),
                dict(sale_id="2", representative="A", sale_amount="-10", rate_percent="5")]
        detail, summary = commissions.calculate_commissions(rows)
        self.assertEqual(detail[0]["commission"], "0.51")
        self.assertEqual(detail[1]["commission"], "-0.50")
        self.assertEqual(summary[0]["total_commission"], "0.01")
        self.assertEqual(summary[0]["net_sales"], "0.10")

    def test_duplicate(self):
        row = dict(sale_id="1", representative="A", sale_amount="10", rate_percent="5")
        with self.assertRaises(ValueError):
            commissions.calculate_commissions([row, row])

    def test_rate_bounds(self):
        for rate in ("-1", "101", "Infinity", "abc"):
            with self.subTest(rate=rate), self.assertRaises(ValueError):
                commissions.calculate_commissions([dict(sale_id="1", representative="A",
                    sale_amount="10", rate_percent=rate)])


class ChecklistTests(unittest.TestCase):
    def test_roundtrip(self):
        rows = close.new_checklist("2026-12")
        self.assertEqual(close.progress(rows), (0, 10))
        updated = close.change_status(rows, "01", True, date(2026, 12, 31))
        self.assertEqual(close.progress(updated), (1, 10))
        self.assertEqual(updated[0]["completed_on"], "2026-12-31")
        self.assertEqual(close.progress(rows), (0, 10))
        repeated = close.change_status(updated, "01", True, date(2027, 1, 1))
        self.assertEqual(repeated[0]["completed_on"], "2026-12-31")
        reopened = close.change_status(updated, "01", False)
        self.assertEqual(close.progress(reopened), (0, 10))
        self.assertEqual(reopened[0]["completed_on"], "")

    def test_invalid_period(self):
        with self.assertRaises(ValueError):
            close.new_checklist("2026-13")

    def test_unknown_task(self):
        with self.assertRaises(ValueError):
            close.change_status(close.new_checklist("2026-12"), "XX", True)


class TableTests(unittest.TestCase):
    def test_csv_xlsx_roundtrip(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            rows = [dict(reference="001", amount="-100.20", description="hello, world")]
            headers = list(rows[0])
            write_table(base / "a.csv", headers, rows)
            write_table(base / "b.xlsx", *read_table(base / "a.csv"))
            self.assertEqual(read_table(base / "b.xlsx"), (headers, rows))
            with self.assertRaises(FileExistsError):
                write_table(base / "a.csv", headers, rows)

    def test_formula_cells_rejected(self):
        from openpyxl import Workbook
        with TemporaryDirectory() as folder:
            p = Path(folder) / "formula.xlsx"
            wb = Workbook()
            wb.active.append(["A"])
            wb.active.append(["=1+1"])
            wb.save(p)
            wb.close()
            with self.assertRaisesRegex(ValueError, "Formula"):
                read_table(p)

    def test_formula_injection_protection(self):
        with TemporaryDirectory() as folder:
            base = Path(folder)
            rows = [dict(label="=1+1", amount="-12.00")]
            write_table(base / "safe.csv", ["label", "amount"], rows)
            self.assertEqual(read_table(base / "safe.csv")[1][0]["label"], "'=1+1")
            write_table(base / "safe.xlsx", ["label", "amount"], rows)
            self.assertEqual(read_table(base / "safe.xlsx")[1][0]["label"], "=1+1")

    def test_duplicate_headers_rejected(self):
        with TemporaryDirectory() as folder:
            p = Path(folder) / "bad.csv"
            p.write_text("a,a\n1,2\n")
            with self.assertRaises(ValueError):
                read_table(p)


class CLITests(unittest.TestCase):
    def test_workflows(self):
        samples = Path(__file__).resolve().parents[1] / "sample_data"
        with TemporaryDirectory() as folder, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            base = Path(folder)
            def run(*args):
                return main([str(a) for a in args])

            report = base / "recon.csv"
            self.assertEqual(run("reconcile", samples/"bank.csv", samples/"ledger.csv", report), 0)
            self.assertEqual(len(read_table(report)[1]), 6)
            self.assertEqual(run("reconcile", samples/"bank.csv", samples/"ledger.csv", report), 1)
            detail, summary = base/"detail.xlsx", base/"summary.csv"
            self.assertEqual(run("commissions", samples/"sales.csv", detail, summary), 0)
            self.assertEqual(read_table(summary)[1][0]["total_commission"], "155.00")
            self.assertEqual(run("convert", detail, base/"detail.csv"), 0)
            self.assertEqual(len(read_table(base/"detail.csv")[1]), 5)
            checklist = base/"close.csv"
            self.assertEqual(run("close", "init", "2026-12", checklist), 0)
            self.assertEqual(run("close", "complete", checklist, "01"), 0)
            self.assertEqual(read_table(checklist)[1][0]["status"], "complete")
            self.assertEqual(run("close", "status", checklist), 0)
            self.assertEqual(run("close", "reopen", checklist, "01"), 0)
            self.assertEqual(read_table(checklist)[1][0]["status"], "open")
            self.assertEqual(run("convert", report, report, "--force"), 1)


if __name__ == "__main__":
    unittest.main()
