# /// script
# requires-python = ">=3.11"
# dependencies = ["openpyxl==3.1.5"]
# ///
"""Export supplementary_tables.xlsx to files GitHub can display.

Writes one CSV per sheet to ``tables/`` and all sheets as Markdown to
``TABLES.md``. Formula cells are exported with the values cached in the
workbook, so save the workbook in Excel or LibreOffice before running this.

    uv run benchmarks/speed/export_tables.py
"""

from __future__ import annotations

import csv
import re
import sys
import zipfile
from pathlib import Path

import openpyxl

HERE = Path(__file__).parent
WORKBOOK = HERE / "supplementary_tables.xlsx"
CSV_DIR = HERE / "tables"
MARKDOWN = HERE / "TABLES.md"


def slug(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


def apply_number_format(value: float, number_format: str) -> str:
    """Render a number as Excel displays it, for the formats this workbook uses.

    Handles sections such as '[>=100]#,##0"×";[>=10]0.0"×";0.00"×"': the first
    section whose condition holds is used; '#,##0' adds thousands separators,
    the digits after '.' set the decimals, and quoted text is appended.
    """
    section = number_format.split(";")[-1]
    for part in number_format.split(";"):
        cond = re.match(r"\[>=([\d.]+)\](.*)", part)
        if not cond or value >= float(cond.group(1)):
            section = cond.group(2) if cond else part
            break
    suffix = "".join(re.findall(r'"([^"]*)"', section))
    pattern = re.sub(r'"[^"]*"', "", section)
    decimals = len(pattern.split(".")[1]) if "." in pattern else 0
    sep = "," if "," in pattern else ""
    return f"{value:{sep}.{decimals}f}{suffix}"


def fmt(cell) -> str:
    value = cell.value
    if value is None:
        return ""
    if isinstance(value, bool):
        return str(value)
    if isinstance(value, (int, float)):
        if cell.number_format == "General":
            if isinstance(value, float) and value.is_integer():
                return str(int(value))
            return repr(value)  # Raw measurements: keep full precision.
        return apply_number_format(value, cell.number_format)
    return str(value).strip()


def sheet_rows(ws) -> list[list[str]]:
    rows = [[fmt(c) for c in row] for row in ws.iter_rows()]
    rows = [r for r in rows if any(r)]
    if not rows:
        return []
    width = max(max((i + 1 for i, v in enumerate(r) if v), default=0) for r in rows)
    return [r[:width] + [""] * (width - len(r[:width])) for r in rows]


def split_sheet(rows: list[list[str]]):
    """Split a sheet into leading notes, a table, and trailing notes.

    A row is a note when only its first cell is filled; the table is the
    block between the first and last row with more than one filled cell.
    """
    wide = [i for i, r in enumerate(rows) if sum(bool(v) for v in r) > 1]
    if not wide:
        return [r[0] for r in rows], [], []
    first, last = wide[0], wide[-1]
    head = [r[0] for r in rows[:first]]
    tail = [" ".join(v for v in r if v) for r in rows[last + 1 :]]
    return head, rows[first : last + 1], tail


def md_cell(value: str) -> str:
    return value.replace("|", "\\|").replace("\n", "<br>")


def md_table(rows: list[list[str]]) -> str:
    header, *body = rows
    lines = [
        "| " + " | ".join(md_cell(v) for v in header) + " |",
        "|" + "---|" * len(header),
    ]
    lines += ["| " + " | ".join(md_cell(v) for v in r) + " |" for r in body]
    return "\n".join(lines)


def uncached_formulas(path: Path) -> list[str]:
    """Formula cells with no cached <v> element.

    openpyxl reads both a missing value and a cached empty string (a formula
    returning "") as None, so check the sheet XML directly.
    """
    with zipfile.ZipFile(path) as zf:
        return [
            f"{sheet}!{m.group(1)}"
            for sheet in sorted(n for n in zf.namelist() if n.startswith("xl/worksheets/sheet"))
            for m in re.finditer(r'<c r="([A-Z]+\d+)"[^>]*>((?:(?!</c>).)*)</c>', zf.read(sheet).decode())
            if "<f" in m.group(2) and "<v" not in m.group(2)
        ]


def main() -> int:
    missing = uncached_formulas(WORKBOOK)
    if missing:
        print(
            f"{len(missing)} formula cells have no cached value (e.g. {missing[:3]}); "
            "open and save the workbook in Excel or LibreOffice, then rerun.",
            file=sys.stderr,
        )
        return 1

    data = openpyxl.load_workbook(WORKBOOK, data_only=True)
    CSV_DIR.mkdir(exist_ok=True)
    for old in CSV_DIR.glob("*.csv"):
        old.unlink()

    md = [
        "# Supplementary tables",
        "",
        "Generated from `supplementary_tables.xlsx` by `export_tables.py`; do not edit by hand.",
        "The workbook is the source: every number in Tables 1 to 3, 5 and 6 is a formula over the run tabs.",
        "The run tabs are only in `tables/`, as CSV.",
        "",
    ]
    for ws in data:
        rows = sheet_rows(ws)
        path = CSV_DIR / f"{slug(ws.title)}.csv"
        with path.open("w", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerows(rows)

        md += [f"## {ws.title}", ""]
        if ws.title.endswith(" runs"):
            md += [f"{len(rows) - 1} rows: see [`tables/{path.name}`](tables/{path.name}).", ""]
            continue
        head, table, tail = split_sheet(rows)
        for note in head:
            md += [f"**{note}**" if note is head[0] else note, ""]
        if table:
            md += [md_table(table), ""]
        for note in tail:
            md += [f"_{note}_", ""]

    MARKDOWN.write_text("\n".join(md).rstrip() + "\n")
    print(f"Wrote {len(data.sheetnames)} CSVs to {CSV_DIR} and {MARKDOWN}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
