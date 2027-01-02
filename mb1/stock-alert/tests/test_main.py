import csv

import main

HEADER = "sku,name,on_hand,daily_units,lead_time_days\n"


def run(tmp_path, text):
    source = tmp_path / "products.csv"
    source.write_text(text, encoding="utf-8")
    report = tmp_path / "report.csv"
    return main.run(str(source), str(report)), report


def test_sample_file_reads_or_skips_every_row(tmp_path, capsys):
    report = tmp_path / "report.csv"
    assert main.run(main.PRODUCTS_PATH, str(report)) == 0
    with open(report, encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [(r["sku"], r["days_of_cover"], r["status"]) for r in rows] == [
        ("LMP-01", "0.0", "REORDER"),
        ("BAG-01", "3.0", "REORDER"),
        ("MUG-01", "20.0", "REORDER"),
        ("MUG-02", "21.0", "OK"),
        ("TEE-01", "50.0", "OK"),
        ("PEN-01", "72.0", "OK"),
        ("CAP-01", "", "NO SALES"),
    ]
    output = capsys.readouterr().out
    assert "Line 9 (BTL-01): on_hand is negative (-5)" in output
    assert "Line 10 (NTB-01): daily_units is missing" in output
    assert "Line 11 (SCK-01): on_hand must be a whole number" in output
    assert "7 products read, 3 to reorder, 3 rows skipped." in output


def test_two_runs_give_the_same_report(tmp_path):
    report = tmp_path / "report.csv"
    main.run(main.PRODUCTS_PATH, str(report))
    first = report.read_bytes()
    main.run(main.PRODUCTS_PATH, str(report))
    assert report.read_bytes() == first


def test_empty_file_shows_a_message_and_keeps_the_old_report(tmp_path, capsys):
    (tmp_path / "report.csv").write_text("old")
    code, report = run(tmp_path, "")
    assert code == 1
    assert report.read_text() == "old"
    output = capsys.readouterr().out
    assert "products.csv is empty" in output and "No new report was written" in output


def test_missing_file_shows_a_message(tmp_path, capsys):
    assert main.run(str(tmp_path / "nothing.csv"), str(tmp_path / "report.csv")) == 1
    assert "nothing.csv was not found" in capsys.readouterr().out
    assert not (tmp_path / "report.csv").exists()


def test_all_rows_bad_gives_a_report_with_column_names_only(tmp_path, capsys):
    code, report = run(tmp_path, HEADER + "A1,Mug,-1,5,14\n")
    assert code == 0
    assert len(report.read_text(encoding="utf-8-sig").splitlines()) == 1
    assert "0 products read, 0 to reorder, 1 rows skipped." in capsys.readouterr().out


def test_locked_report_shows_a_message(tmp_path, monkeypatch, capsys):
    def locked(*args):
        raise PermissionError

    monkeypatch.setattr(main, "write_report", locked)
    code, _ = run(tmp_path, HEADER + "A1,Mug,100,5,14\n")
    assert code == 1
    assert "could not be written" in capsys.readouterr().out


def test_the_report_is_refused_as_input(tmp_path, capsys):
    path = tmp_path / "report.csv"
    path.write_text("old")
    assert main.run(str(path), str(path)) == 1
    assert path.read_text() == "old"
    assert "report itself" in capsys.readouterr().out
