"""Runs the stock alert and prints the results. The rules live in rules.py."""

import os
import sys

from files import read_rows, write_report
from rules import check_rows, format_days, sort_products

# Both files sit next to main.py, wherever the program is started from.
HERE = os.path.dirname(os.path.abspath(__file__))
PRODUCTS_PATH = os.path.join(HERE, "products.csv")
REPORT_PATH = os.path.join(HERE, "reorder_report.csv")

USAGE = """Usage:
  python main.py             check products.csv
  python main.py other.csv   check another file"""


def print_results(products, skipped):
    """Print the table, the skipped rows and the counts."""
    print(f"{'SKU':<10}  {'Name':<24}  {'Days':>8}  {'Limit':>6}  Status")
    print("-" * 64)
    for p in products:
        days = format_days(p["days_of_cover"]) or "-"
        print(f"{p['sku']:<10}  {p['name']:<24}  {days:>8}  {p['limit_days']:>6}  {p['status']}")

    if skipped:
        print("\nSkipped rows:")
        for line, sku, reason in skipped:
            print(f"  Line {line} ({sku or 'no sku'}): {reason}")

    reorder = sum(p["status"] == "REORDER" for p in products)
    print(f"\n{len(products)} products read, {reorder} to reorder, {len(skipped)} rows skipped.")


def run(products_path, report_path):
    """Read, check, sort, write and print. Returns 0 if it worked and 1 if it did not."""
    if os.path.realpath(products_path) == os.path.realpath(report_path):
        print("Error: that file is the report itself. Choose a products file.")
        return 1

    try:
        rows = read_rows(products_path)
    except ValueError as error:
        print(error)
        print("No new report was written.")
        return 1

    products, skipped = check_rows(rows)
    products = sort_products(products)
    print_results(products, skipped)

    report_name = os.path.basename(report_path)
    try:
        write_report(report_path, products)
    except OSError:
        print(f"Error: {report_name} could not be written. If it is open in Excel, close it and try again.")
        return 1
    print(f"Report saved to {report_name}.")
    return 0


if __name__ == "__main__":
    # Some Windows terminals cannot show every letter. Show '?' instead of crashing.
    sys.stdout.reconfigure(errors="replace")
    if len(sys.argv) > 2 or sys.argv[1:] in (["-h"], ["--help"]):
        print(USAGE)
        sys.exit(1 if len(sys.argv) > 2 else 0)
    sys.exit(run(sys.argv[1] if len(sys.argv) == 2 else PRODUCTS_PATH, REPORT_PATH))
