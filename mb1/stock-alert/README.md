# Seller Stock Alert

A small command-line program that tells an online seller which products to reorder before they run out. It reads `products.csv` and writes `reorder_report.csv`, with the products that will run out soonest at the top. The sample data is made up.

## Setup

You need Python 3.10 or newer. The program itself needs nothing else. To run the tests, install `pytest` from this folder:

```
python -m pip install -r requirements.txt
```

## Run

From this folder:

```
python main.py
```

You should see a table of 7 products, 3 of them marked REORDER, and 3 skipped rows with the reasons. The sample file has bad rows on purpose.

To check another file:

```
python main.py other.csv
```

The report is always saved next to `main.py` and replaces the previous one.

## The input file

The first line must be `sku,name,on_hand,daily_units,lead_time_days`.

## How it decides

Days of cover = units on hand / units sold per day.

| Status | When |
|---|---|
| REORDER | Days of cover is less than lead time + 7 |
| OK | Days of cover is lead time + 7 or more |
| NO SALES | `daily_units` is 0 |

Rows with a missing, negative or invalid value, or a repeated `sku`, are skipped and listed with the reason.

## Test

From this folder:

```
python -m pytest -q
```

The tests use temporary files, so your report is never touched.

## Files

| File | What it does |
|---|---|
| `main.py` | Runs the program and prints the results |
| `rules.py` | Checks rows, works out days of cover and decides the status |
| `files.py` | Reads the products file and writes the report |
| `products.csv` | Made-up sample data |

The requirements and design are in `Design/stock-alert/`.
