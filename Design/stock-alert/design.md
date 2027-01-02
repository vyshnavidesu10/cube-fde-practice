# Seller Stock Alert: design

Status: draft for vyshu to review, 2 January 2027.
Based on `requirements.md`. Codes such as R3 and E8 refer to the rules and error cases there.

## 1. Language and libraries

| Choice | What we use | Why |
|---|---|---|
| Language | Python 3.10 or newer | Asked for by the problem |
| Reading and writing CSV | `csv`, built into Python | It handles quotes and commas inside names |
| Numbers | `Decimal`, built into Python | Ordinary decimals can be slightly off, which matters exactly at the limit |
| Tests | `pytest` | The only thing to install |

## 2. Folder structure

```
mb1/
└── stock-alert/
    ├── README.md            what it does and how to run it
    ├── main.py              runs the program and prints messages
    ├── rules.py             checks rows and decides the status
    ├── files.py             reads products.csv, writes the report
    ├── products.csv         made-up sample data
    ├── requirements.txt     one line: pytest
    ├── pytest.ini           tells pytest where the tests are
    ├── .gitignore           keeps the report out of Git
    └── tests/
        ├── test_rules.py
        ├── test_files.py
        └── test_main.py
```

**The main idea:** `rules.py` never opens a file or prints. `files.py` is the only one that touches files. `main.py` joins them.

## 3. The program's data

A **row** is what `csv` gives us: a dictionary of text, such as `{"sku": "A1", "on_hand": "100", ...}`.

A **product** is a checked row, with real numbers and the results added:

```python
{"sku": "A1", "name": "Mug", "on_hand": 100, "daily_units": Decimal("5"),
 "lead_time_days": 14, "days_of_cover": Decimal("20"), "limit_days": 21, "status": "REORDER"}
```

`days_of_cover` is `None` for NO SALES.

## 4. Files and functions

### rules.py

`SAFETY_DAYS = 7` is at the top.

| Function | What it does | Covers |
|---|---|---|
| `row_problems(row)` | Returns a list of what is wrong with a row. An empty list means it is good | R5, E1, E3 |
| `make_product(row)` | Turns a good row into a product with its cover, limit and status | R2, R3, R4 |
| `check_rows(rows)` | Goes through all the rows. Returns the products and the skipped rows with reasons | R1, R5, E2 |
| `sort_products(products)` | Fewest days first, then by `sku`. NO SALES last | R7, R8 |
| `format_days(days)` | Returns the cover as text with 1 decimal place, rounded down | R2 |

### files.py

| Function | What it does | Covers |
|---|---|---|
| `read_rows(path)` | Returns a list of (line number, row). Raises `ValueError` with a clear message if the file cannot be used | R1, R6, E4, E5, E8, E9 |
| `write_report(path, products)` | Writes a temporary file, then swaps it in, so a failed write cannot spoil the old report | R7, E7 |

### main.py

| Function | What it does | Covers |
|---|---|---|
| `print_results(products, skipped)` | Prints the table, the skipped rows and the counts | R5 |
| `run(products_path, report_path)` | Reads, checks, sorts, writes and prints. Returns 0 if it worked, 1 if not | All |

## 5. Flow diagram

```
   Start main.py
         |
         v
  Read products.csv --- missing, empty or ---> Show a message
         |              unreadable             and stop
         v
  Take the next row <--------------------+
         |                               |
         v                               |
  Is the row good? --no--> Keep reason --+
         |                               |
        yes                              |
         v                               |
  daily_units is 0? --yes--> NO SALES ---+
         |                               |
         no                              |
         v                               |
  cover = on_hand / daily_units          |
  cover < lead time + 7?                 |
     yes: REORDER    no: OK -------------+
         |
         | no more rows
         v
  Sort, fewest days first
         |
         v
  Write reorder_report.csv --- failed ---> Show a message
         |                                 and stop
         v
  Print the table and the skipped rows
```

## 6. Test plan

Run `python -m pytest` inside `mb1/stock-alert/`. The tests use temporary files.

| File | What it checks |
|---|---|
| `test_rules.py` | The worked example, exactly at the limit, just under it, no sales, every kind of bad value, repeated codes, order and rounding (R2 to R5, R7, E1 to E3) |
| `test_files.py` | Reading good, missing, empty, damaged and Excel files. A failed write keeps the old report (R1, R6, R7, E4, E5, E7 to E9) |
| `test_main.py` | Whole runs: the sample file, two identical runs, messages instead of crashes, all rows bad, and refusing the report as input (R1, R5 to R8, E6, E10) |

### Checks by hand

1. Run `python main.py`. Compare the table with `products.csv`.
2. Open `reorder_report.csv`. The fewest days are first.
3. Run `python main.py nothing.csv`. A clear message appears.
4. Open the report in Excel and run again. A clear message appears.

## 7. Build order

1. `rules.py` with `test_rules.py`.
2. `files.py` with `test_files.py`.
3. `main.py` with `test_main.py` and the sample `products.csv`.
4. The README and the checks by hand.
