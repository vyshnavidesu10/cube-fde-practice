"""The rules of the stock alert. No files and no printing here."""

import re
from decimal import ROUND_DOWN, Decimal

COLUMNS = ["sku", "name", "on_hand", "daily_units", "lead_time_days"]
SAFETY_DAYS = 7

WHOLE_NUMBER = re.compile(r"[0-9]{1,9}")
NUMBER = re.compile(r"[0-9]{1,9}(\.[0-9]{1,4})?")
NEGATIVE = re.compile(r"-[0-9]+(\.[0-9]+)?")


def row_problems(row):
    """Return a list of what is wrong with a row. An empty list means the row is good."""
    # csv puts any values beyond the last column under the key None.
    if None in row:
        return ["too many values (put quotes around a name that has a comma)"]

    problems = []
    for column in COLUMNS:
        value = (row[column] or "").strip()
        if value == "":
            problems.append(f"{column} is missing")
        elif column in ("sku", "name"):
            continue
        elif NEGATIVE.fullmatch(value):
            problems.append(f"{column} is negative ({value})")
        elif column == "daily_units" and not NUMBER.fullmatch(value):
            problems.append(f"{column} must be a number such as 5 or 2.5, not '{value}'")
        elif column != "daily_units" and not WHOLE_NUMBER.fullmatch(value):
            problems.append(f"{column} must be a whole number such as 14, not '{value}'")
    return problems


def make_product(row):
    """Turn a good row into a product with its days of cover, limit and status."""
    on_hand = int(row["on_hand"])
    daily_units = Decimal(row["daily_units"].strip())
    lead_time_days = int(row["lead_time_days"])
    limit_days = lead_time_days + SAFETY_DAYS

    if daily_units == 0:
        days_of_cover = None
        status = "NO SALES"
    else:
        days_of_cover = on_hand / daily_units
        status = "REORDER" if days_of_cover < limit_days else "OK"

    return {
        "sku": row["sku"].strip(),
        "name": row["name"].strip(),
        "on_hand": on_hand,
        "daily_units": daily_units,
        "lead_time_days": lead_time_days,
        "days_of_cover": days_of_cover,
        "limit_days": limit_days,
        "status": status,
    }


def check_rows(rows):
    """Check every (line number, row). Return (products, skipped).

    `skipped` is a list of (line number, sku, reason)."""
    products = []
    skipped = []
    seen = set()
    for line, row in rows:
        sku = (row["sku"] or "").strip()
        problems = row_problems(row)
        if not problems and sku in seen:
            problems = ["this sku was already used on an earlier line"]
        if problems:
            skipped.append((line, sku, "; ".join(problems)))
        else:
            seen.add(sku)
            products.append(make_product(row))
    return products, skipped


def sort_products(products):
    """Fewest days of cover first, then by sku. NO SALES products come last."""
    def key(product):
        days = product["days_of_cover"]
        no_sales = days is None
        return (no_sales, 0 if no_sales else days, product["sku"])

    return sorted(products, key=key)


def format_days(days):
    """Show days with 1 decimal place. Rounds down, so 20.99 never looks like 21.0."""
    if days is None:
        return ""
    return str(days.quantize(Decimal("0.1"), rounding=ROUND_DOWN))
