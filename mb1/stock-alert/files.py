"""Reads products.csv and writes the report. The only file that touches the disk."""

import csv
import io
import os

from rules import COLUMNS, format_days

REPORT_COLUMNS = COLUMNS + ["days_of_cover", "limit_days", "status"]


def read_rows(path):
    """Return a list of (line number, row). Raises ValueError with a clear message
    if the file cannot be used."""
    name = os.path.basename(path)
    try:
        # utf-8-sig also accepts the invisible mark that Excel puts at the start of a file.
        with open(path, encoding="utf-8-sig", newline="") as f:
            text = f.read()
    except FileNotFoundError:
        raise ValueError(f"Error: {name} was not found. Check the name and the folder.") from None
    except UnicodeDecodeError:
        raise ValueError(
            f"Error: {name} is not a readable CSV file. In Excel, save it as 'CSV UTF-8'."
        ) from None
    except OSError:
        raise ValueError(f"Error: {name} could not be opened.") from None

    if text.strip() == "":
        raise ValueError(f"Error: {name} is empty.")

    try:
        reader = csv.DictReader(io.StringIO(text, newline=""))
        reader.fieldnames = [column.strip() for column in reader.fieldnames or []]
        missing = [column for column in COLUMNS if column not in reader.fieldnames]
        if missing:
            raise ValueError(
                f"Error: {name} has no column named {', '.join(missing)}. "
                f"The first line must be: {','.join(COLUMNS)}"
            )
        rows = [(reader.line_num, row) for row in reader]
    except csv.Error:
        raise ValueError(f"Error: {name} is not a readable CSV file.") from None

    if not rows:
        raise ValueError(f"Error: {name} has column names but no products.")
    return rows


def write_report(path, products):
    """Write a temporary file, then swap it in, so a failed write cannot spoil the old report.
    Raises OSError if it fails."""
    temporary = path + ".tmp"
    try:
        with open(temporary, "w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, REPORT_COLUMNS)
            writer.writeheader()
            for product in products:
                writer.writerow({**product, "days_of_cover": format_days(product["days_of_cover"])})
        os.replace(temporary, path)
    except OSError:
        if os.path.isfile(temporary):
            os.remove(temporary)
        raise
