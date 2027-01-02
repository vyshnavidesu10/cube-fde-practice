import pytest

import files
from files import read_rows, write_report
from rules import make_product

HEADER = "sku,name,on_hand,daily_units,lead_time_days\n"
GOOD = HEADER + "A1,Mug,100,5,14\n"


def save(tmp_path, text, encoding="utf-8"):
    path = tmp_path / "products.csv"
    path.write_bytes(text.encode(encoding))
    return str(path)


def product():
    return make_product({"sku": "A1", "name": "Mug", "on_hand": "100", "daily_units": "5", "lead_time_days": "14"})


def test_rows_are_read_with_their_line_numbers(tmp_path):
    rows = read_rows(save(tmp_path, GOOD + '\nB2,"Bag, large",1,2,3\n'))
    assert [line for line, _ in rows] == [2, 4]   # line 3 is blank
    assert rows[1][1]["name"] == "Bag, large"


def test_excel_utf8_file_is_read(tmp_path):
    assert read_rows(save(tmp_path, GOOD, "utf-8-sig"))[0][1]["sku"] == "A1"


def test_missing_file(tmp_path):
    with pytest.raises(ValueError, match="nothing.csv was not found"):
        read_rows(str(tmp_path / "nothing.csv"))


@pytest.mark.parametrize("text", ["", "\n \n"])
def test_empty_file(tmp_path, text):
    with pytest.raises(ValueError, match="is empty"):
        read_rows(save(tmp_path, text))


def test_column_names_but_no_products(tmp_path):
    with pytest.raises(ValueError, match="no products"):
        read_rows(save(tmp_path, HEADER))


def test_missing_column_is_named(tmp_path):
    with pytest.raises(ValueError, match="no column named daily_units"):
        read_rows(save(tmp_path, "sku,name,on_hand,lead_time_days\nA1,Mug,100,14\n"))


def test_file_that_is_not_text(tmp_path):
    with pytest.raises(ValueError, match="not a readable CSV"):
        read_rows(save(tmp_path, GOOD, "utf-16"))


def test_a_folder_is_refused(tmp_path):
    with pytest.raises(ValueError, match="could not be opened"):
        read_rows(str(tmp_path))


def test_report_contents(tmp_path):
    path = tmp_path / "report.csv"
    write_report(str(path), [product()])
    assert path.read_text(encoding="utf-8-sig").splitlines() == [
        "sku,name,on_hand,daily_units,lead_time_days,days_of_cover,limit_days,status",
        "A1,Mug,100,5,14,20.0,21,REORDER"]


def test_failed_write_keeps_the_old_report_and_leaves_no_temporary_file(tmp_path, monkeypatch):
    path = tmp_path / "report.csv"
    path.write_text("old")

    def locked(*args):
        raise PermissionError

    monkeypatch.setattr(files.os, "replace", locked)
    with pytest.raises(OSError):
        write_report(str(path), [product()])
    assert path.read_text() == "old"
    assert [p.name for p in tmp_path.iterdir()] == ["report.csv"]
