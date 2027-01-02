from decimal import Decimal

import pytest

from rules import check_rows, format_days, make_product, row_problems, sort_products


def row(**changes):
    """A good row (the worked example), with any changes."""
    values = {"sku": "A1", "name": "Mug", "on_hand": "100", "daily_units": "5", "lead_time_days": "14"}
    return {**values, **changes}


def test_worked_example_is_20_days_and_reorder():
    product = make_product(row())
    assert product["days_of_cover"] == 20
    assert product["limit_days"] == 21
    assert product["status"] == "REORDER"


@pytest.mark.parametrize("on_hand, status", [("0", "REORDER"), ("104", "REORDER"), ("105", "OK"), ("200", "OK")])
def test_reorder_only_when_cover_is_under_the_limit(on_hand, status):
    assert make_product(row(on_hand=on_hand))["status"] == status


def test_decimal_sales_are_exact_at_the_limit():
    assert make_product(row(on_hand="63", daily_units="3.0"))["status"] == "OK"
    assert make_product(row(on_hand="63", daily_units="3.0001"))["status"] == "REORDER"


@pytest.mark.parametrize("zero", ["0", "0.0"])
def test_zero_daily_units_is_no_sales(zero):
    product = make_product(row(daily_units=zero))
    assert product["status"] == "NO SALES"
    assert product["days_of_cover"] is None


@pytest.mark.parametrize("column", ["on_hand", "daily_units", "lead_time_days"])
def test_negative_numbers_are_named_in_the_reason(column):
    assert row_problems(row(**{column: "-5"})) == [f"{column} is negative (-5)"]


@pytest.mark.parametrize("column", ["sku", "name", "on_hand", "daily_units", "lead_time_days"])
@pytest.mark.parametrize("empty", ["", "  ", None])
def test_missing_values_are_named_in_the_reason(column, empty):
    assert row_problems(row(**{column: empty})) == [f"{column} is missing"]


@pytest.mark.parametrize("column, value", [
    ("on_hand", "abc"), ("on_hand", "2.5"), ("on_hand", "1,200"), ("lead_time_days", "two"),
    ("daily_units", "nan"), ("daily_units", "inf"), ("daily_units", "1e5"), ("on_hand", "9" * 50),
])
def test_values_that_are_not_plain_numbers_are_refused(column, value):
    problems = row_problems(row(**{column: value}))
    assert len(problems) == 1
    assert column in problems[0] and value in problems[0]


def test_every_problem_in_a_row_is_listed():
    assert row_problems(row(on_hand="-1", daily_units="")) == [
        "on_hand is negative (-1)", "daily_units is missing"]


def test_too_many_values_is_refused():
    assert "too many values" in row_problems({**row(), None: ["14"]})[0]


def test_good_rows_are_kept_and_bad_ones_skipped_with_their_line():
    products, skipped = check_rows([(2, row()), (3, row(sku="B2", on_hand="-5")), (4, row(sku="C3"))])
    assert [p["sku"] for p in products] == ["A1", "C3"]
    assert skipped == [(3, "B2", "on_hand is negative (-5)")]


def test_repeated_sku_keeps_the_first_row():
    products, skipped = check_rows([(2, row()), (3, row(on_hand="1"))])
    assert [p["on_hand"] for p in products] == [100]
    assert skipped[0][0] == 3 and "already used" in skipped[0][2]


def test_a_skipped_row_does_not_block_a_later_good_row_with_the_same_sku():
    products, skipped = check_rows([(2, row(on_hand="")), (3, row())])
    assert len(products) == 1 and len(skipped) == 1


def test_order_is_fewest_days_then_sku_then_no_sales():
    rows = [row(sku="Z", daily_units="0"), row(sku="C"), row(sku="B"), row(sku="A", on_hand="500"),
            row(sku="D", on_hand="0")]
    products = sort_products([make_product(r) for r in rows])
    assert [p["sku"] for p in products] == ["D", "B", "C", "A", "Z"]


def test_days_are_rounded_down_and_empty_for_no_sales():
    assert format_days(Decimal("20.99")) == "20.9"
    assert format_days(Decimal("20")) == "20.0"
    assert format_days(None) == ""
