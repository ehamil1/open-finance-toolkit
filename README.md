# Open Finance Toolkit

A local-first, MIT-licensed Python toolkit for routine accounting and finance operations. It is designed for accountants, small businesses, and finance teams who need transparent, customizable automation without sending financial data to a third-party AI service.

**Status:** Initial development release (v0.1.0). No adoption, download, contribution, or production-readiness claims are made.

## What works today

| Tool | Function |
|---|---|
| Reconciliation | Matches bank and ledger by exact reference and signed amount; reports missing records, mismatches, and duplicate references for manual review. |
| CSV / Excel processor | Converts CSV to XLSX and XLSX to CSV, optionally selecting a worksheet. |
| Commission calculator | Computes flat-rate commissions by transaction, supports negative sales/refunds, and aggregates by representative. |
| Month-end close | Generates a ten-task checklist, shows progress, records completion dates, and reopens tasks. |

The goal is to fill a gap between ad hoc spreadsheets and costly enterprise automation software with small, auditable tools that can be inspected and adapted by finance professionals.

## Getting started

Requirements: Python 3.10+, a terminal, and an internet connection once to install the Excel dependency. See [GitHub upload guide](docs/GITHUB_UPLOAD.md) for publishing instructions.

1. Download/extract the repository and open Terminal in the project folder (the folder containing this README).
2. Create and activate a virtual environment.

macOS / Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, use the virtual environment executable directly, e.g. `.venv\Scripts\python.exe -m pip install -r requirements.txt` and substitute that executable for `python` in the commands below.

3. Install requirements and verify the toolkit:

```sh
python -m pip install -r requirements.txt
python -m open_finance_toolkit --help
python -m unittest discover -s tests -v
```

Optional: `python -m pip install -e .` enables the shorter `open-finance` command.

## Run the sample workflows

The included datasets are wholly synthetic. Commands create the `outputs/` directory automatically.

### 1. Bank reconciliation

```sh
python -m open_finance_toolkit reconcile sample_data/bank.csv sample_data/ledger.csv outputs/reconciliation.csv
```

Expected: two matches, one amount mismatch, one bank-only reference, one ledger-only reference, and one duplicate-review reference. The signed difference is bank minus ledger. A duplicate group is always flagged even if group totals agree.

Input columns for both files: `reference,amount`. Use the same sign convention on both sides (deposits positive; payments negative). References are case-sensitive and trimmed. Extra columns are ignored. Output has one row per unique reference, including source row counts and grouped totals. No automatic fuzzy matching or journal entries.

### 2. Sales commissions

```sh
python -m open_finance_toolkit commissions sample_data/sales.csv outputs/commission_detail.xlsx outputs/commission_summary.csv
```

Required fields: `sale_id,representative,sale_amount,rate_percent`. A rate of 5 means 5%, not 0.05. IDs must be unique. Negative sales reduce commissions. Commissions are rounded per transaction to cents using half-up rounding and then summed.

Expected summary:

| Representative | Net sales | Commission |
|---|---:|---:|
| Demo Rep A | 3,599.99 | 155.00 |
| Demo Rep B | 800.00 | 60.00 |

Real commission policies may require quotas, tiers, caps, dispute handling or payout timing. This initial tool supports flat transaction rates only.

### 3. Excel and CSV conversion

```sh
python -m open_finance_toolkit convert sample_data/sales.csv outputs/sales.xlsx
python -m open_finance_toolkit convert outputs/sales.xlsx outputs/sales_roundtrip.csv
```

Only `.csv` (UTF-8, comma-delimited) and `.xlsx` are supported. XLSX files use the first worksheet by default; add `--sheet "Sheet Name"` to convert or commissions, or `--bank-sheet` and `--ledger-sheet` to reconcile. Input spreadsheet formulas and error cells are rejected: export values first. Conversion is tabular and text-preserving; it does not preserve styles, workbook formulas or native numeric data types. XLSX output cells are stored as text, including amounts, so convert them to numbers in Excel before performing spreadsheet arithmetic. CSV exports prefix potentially executable formula-like text with an apostrophe for safer spreadsheet opening.

### 4. Month-end close checklist

```sh
python -m open_finance_toolkit close init 2026-12 outputs/close.csv
python -m open_finance_toolkit close status outputs/close.csv
python -m open_finance_toolkit close complete outputs/close.csv 01
python -m open_finance_toolkit close reopen outputs/close.csv 01
```

The checklist is persisted locally. Completion uses the computer's current local date; repeating completion retains the original completion date. Owners are generic role labels, editable in the file. You may add tasks with unique IDs and valid statuses. Use text-formatted task IDs to preserve leading zeros. XLSX checklists are also supported. Each period needs a separate file.

## Safety and scope

- All example data is synthetic. Never commit employer data, client records, credentials or private exports. Put private inputs in the ignored `private_data/` folder.
- CSV / XLSX files must have a unique, nonempty header row and rectangular data; blanks are skipped.
- Amounts are decimal values, rounded to cents, without currency symbols, separators, or currency conversion. Use single-currency inputs.
- Existing output files are protected unless `--force` is provided; checklist completion/reopening intentionally updates its own file.
- Review all outputs against source records and applicable business policies. This toolkit is not a substitute for accounting controls, review, payroll compliance, or professional judgment.
- No AI API, credential, cloud database, employer integration or telemetry is required. The initial release is a command-line toolkit, not an AI agent or graphical interface.

## Contribute

See [CONTRIBUTING.md](CONTRIBUTING.md), [roadmap](docs/ROADMAP.md), and [MIT license](LICENSE). Feature ideas, synthetic test cases, accessibility improvements and documentation fixes are welcome. Actual contribution and adoption metrics should be reported only after they exist.
