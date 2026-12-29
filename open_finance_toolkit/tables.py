"""Read and write simple, header-based CSV and XLSX datasets."""
import csv
from datetime import date, datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import BadZipFile


def _text(value):
    if value is None:
        return ""
    if isinstance(value, datetime):
        return value.isoformat(sep=" ")
    if isinstance(value, date):
        return value.isoformat()
    return str(value)


def _parse(records):
    records = iter(records)
    try:
        headers = [str(h).strip() for h in next(records)]
    except StopIteration:
        raise ValueError("Input is empty; expected a header row.") from None
    if not headers or any(not h for h in headers) or len(set(headers)) != len(headers):
        raise ValueError("Column headers must be nonempty and unique.")
    rows = []
    for number, row in enumerate(records, 2):
        values = [_text(v) for v in row]
        if not any(v.strip() for v in values):
            continue
        if len(values) != len(headers):
            raise ValueError(f"Row {number}: expected {len(headers)} columns, found {len(values)}.")
        rows.append(dict(zip(headers, values)))
    return headers, rows


def read_table(path, sheet=None):
    """Return (headers, rows). XLSX formulas are rejected instead of evaluated."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        if sheet is not None:
            raise ValueError("A sheet name can only be used with XLSX.")
        with path.open(encoding="utf-8-sig", newline="") as f:
            return _parse(csv.reader(f))
    if path.suffix.lower() == ".xlsx":
        from openpyxl import load_workbook
        from openpyxl.utils.exceptions import InvalidFileException
        with path.open("rb") as f:
            try:
                wb = load_workbook(f, read_only=True, data_only=False, keep_links=False)
            except (BadZipFile, InvalidFileException, KeyError) as exc:
                raise ValueError(f"Invalid XLSX workbook: {path}") from exc
            try:
                if sheet is not None and sheet not in wb.sheetnames:
                    raise ValueError(f"Worksheet not found: {sheet}")
                ws = wb[sheet] if sheet is not None else wb.worksheets[0]
                def records():
                    for row in ws.iter_rows():
                        if any(c.data_type == "f" for c in row):
                            raise ValueError("Formula cells are unsupported. Export values only first.")
                        if any(c.data_type == "e" for c in row):
                            raise ValueError("Spreadsheet error cells are unsupported.")
                        yield [_text(c.value) for c in row]
                return _parse(records())
            finally:
                wb.close()
    raise ValueError("Supported input formats: .csv and .xlsx")


def require_columns(headers, required):
    missing = set(required) - set(headers)
    if missing:
        raise ValueError("Missing columns: " + ", ".join(sorted(missing)))


def _safe_csv(value):
    # Prevent spreadsheet formula injection from user-controlled strings.
    s = _text(value)
    stripped = s.lstrip()
    if stripped.startswith(("=", "+", "-", "@")):
        # Preserve ordinary signed numeric values.
        from decimal import Decimal, InvalidOperation
        try:
            if Decimal(stripped).is_finite() and not stripped.startswith("="):
                return s
        except InvalidOperation:
            pass
        return "'" + s
    if s.startswith(("\t", "\r", "\n")):
        return "'" + s
    return s


def write_table(path, headers, rows, *, overwrite=False):
    """Atomically write a table; do not overwrite files without explicit permission."""
    path = Path(path)
    if path.exists() and not overwrite:
        raise FileExistsError(f"Output already exists: {path}. Use --force to replace it.")
    suffix = path.suffix.lower()
    if suffix not in (".csv", ".xlsx"):
        raise ValueError("Supported output formats: .csv and .xlsx")
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, suffix=suffix, delete=False) as f:
        temp = Path(f.name)
    try:
        if suffix == ".csv":
            with temp.open("w", encoding="utf-8", newline="") as f:
                writer = csv.writer(f)
                writer.writerow([_safe_csv(h) for h in headers])
                for row in rows:
                    writer.writerow([_safe_csv(row.get(h, "")) for h in headers])
        else:
            from openpyxl import Workbook
            from openpyxl.cell import WriteOnlyCell
            wb = Workbook(write_only=True)
            ws = wb.create_sheet("Data")
            def cell(value):
                c = WriteOnlyCell(ws, value=_text(value))
                c.data_type = "s"
                return c
            ws.append([cell(h) for h in headers])
            for row in rows:
                ws.append([cell(row.get(h, "")) for h in headers])
            wb.save(temp)
        if path.exists() and not overwrite:
            raise FileExistsError(f"Output already exists: {path}")
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)
