# Seller Stock Alert: requirements

Status: draft for vyshu to review, 2 January 2027.
Items marked **(assumed)** were not in the original rules. They are suggested defaults and are easy to change.

## 1. Goal

Build a small Python program that reads a list of products from a CSV file and tells an online seller which ones to reorder before they run out. It uses made-up data only.

It is done when every check in section 6 passes.

## 2. Features

| # | Feature | Covered by |
|---|---|---|
| F1 | Read every product from `products.csv` | R1 |
| F2 | Mark each product REORDER, OK or NO SALES | R2, R3, R4 |
| F3 | Skip bad rows and say why | R5 |
| F4 | Clear messages when the file cannot be used | R6 |
| F5 | Write a sorted report, `reorder_report.csv` | R7, R8 |

**Out of scope (assumed):** suggesting how many units to order, changing the 7 safety days from the command line, an HTML report, several warehouses.

## 3. Input and output

**Input, `products.csv`.** The first line holds the column names.

| Column | Meaning | What is accepted (assumed) |
|---|---|---|
| `sku` | The product's code | Any text, but each code only once |
| `name` | The product's name | Any text |
| `on_hand` | Units in stock | A whole number, 0 or more |
| `daily_units` | Units sold per day | A number, 0 or more, with up to 4 decimal places |
| `lead_time_days` | Days for a new order to arrive | A whole number, 0 or more |

Numbers may have up to 9 digits before the decimal point, with no commas or symbols.

**Output, `reorder_report.csv` (columns assumed).** The five input columns, then:

| Column | Meaning |
|---|---|
| `days_of_cover` | How many days the stock lasts, to 1 decimal place. Empty for NO SALES |
| `limit_days` | Lead time + 7 |
| `status` | REORDER, OK or NO SALES |

**The calculation:** days of cover = units on hand / units sold per day.
Example: 100 on hand, 5 sold a day, 14 days lead time. Cover is 100 / 5 = 20 days. The limit is 14 + 7 = 21 days. 20 is less than 21, so REORDER.

## 4. Rules

R1 to R8 are the rules from the original request.

| # | When this happens | This must happen |
|---|---|---|
| R1 | You run it with `products.csv` | Every product is read |
| R2 | A product has stock for fewer days than lead time + 7 | It is marked REORDER |
| R3 | A product has enough stock | It is marked OK |
| R4 | `daily_units` is 0 | It is marked NO SALES, with no divide-by-zero crash |
| R5 | A row has a negative or missing value | The row is skipped and listed with the reason |
| R6 | The file is missing or empty | A clear message, and no crash |
| R7 | The run finishes | `reorder_report.csv` is written, fewest days of stock first |
| R8 | You run it twice on the same file | The report is the same both times |

**Details that make the rules exact (assumed):**

- **Exactly at the limit (R2, R3):** cover equal to lead time + 7 is OK, because the rule says "fewer".
- **Rounding (R2, R7):** the decision and the order use the exact number. Only the number shown is shortened, and always downwards, so 20.99 is shown as 20.9 and never as 21.0 next to REORDER.
- **Order (R7):** products with the same cover are in `sku` order. NO SALES products come last, because their stock never runs out.
- **Several problems in one row (R5):** all of them are listed.
- **Where files are:** both files are next to the program. Another input file can be named: `python main.py other.csv`.

## 5. Error and edge cases

R4, R5 and R6 above are the error cases from the original request. The ones below are assumed.

| # | Case | Expected behaviour |
|---|---|---|
| E1 | A value is not a number, such as `abc`, or `on_hand` is `2.5` | The row is skipped with the reason |
| E2 | The same `sku` appears again | The first row is kept and the later one is skipped |
| E3 | A row has too many values, such as a name with an unquoted comma | The row is skipped with the reason |
| E4 | A column is missing from the first line | A message names the missing column. No report is written |
| E5 | The file has column names but no products | A message says so. No report is written |
| E6 | Every row is bad | The reasons are listed, and the report has column names only |
| E7 | The report cannot be written, for example because it is open in Excel | A clear message, and the old report is unchanged |
| E8 | The file is not a readable CSV text file | A clear message, and no crash |
| E9 | The file was saved by Excel as "CSV UTF-8" | It is read normally |
| E10 | The input file is the report itself | It is refused, so that the input is not overwritten |

When no report is written, an older report is left as it was, and the message says that no new one was written.

## 6. How to check each rule

| Check | Steps | Pass if |
|---|---|---|
| R1 | Run with the sample file | Products read + rows skipped = rows in the file |
| R2 | 100 on hand, 5 a day, 14 days lead time | 20.0 days, REORDER |
| R3 | The same with 105, then 200 on hand | Both are OK (105 is exactly at the limit) |
| R4 | `daily_units` of 0 | NO SALES, and no crash |
| R5 | One row with `-5` and one with an empty value | Both are skipped, with line number and reason |
| R6 | Name a file that does not exist, then an empty file | A clear message each time |
| R7 | Open `reorder_report.csv` | Fewest days first, NO SALES last |
| R8 | Run twice and compare the reports | They are identical |
| E1 to E10 | Create each case in a test | The behaviour in section 5 |

All of these are automatic tests. R1, R5, R6 and R7 should also be tried by hand.
