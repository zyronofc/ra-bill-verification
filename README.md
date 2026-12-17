# RA Bill Verification Tool

A Python tool that checks contractor **Running Account (RA) bills** against the **Bill of Quantities (BOQ)** and the quantities measured from drawings, flags errors, and calculates the amount that should actually be paid.

I verify 16+ RA bills a month across infrastructure projects (PWD and Minor Irrigation). About 1 in 5 bills has an error, and catching them has saved ₹2 to 15 lakh per bill. This project turns the checks I run by hand into a repeatable, auditable tool.

> All data in this repository is synthetic and for demonstration only.

## What it checks

| Check | Why it matters |
|---|---|
| **Item not in BOQ** | Extra items need a separate approval before payment |
| **Rate mismatch** | Billed rate must equal the agreed BOQ rate |
| **Unit mismatch** | Catches cum vs sqm style slips that distort amounts |
| **Arithmetic error** | Quantity × rate must equal the claimed amount |
| **Claimed qty > measured qty** | Quantity must be backed by drawings or site measurement |
| **Cumulative qty > BOQ** | Total billed to date cannot cross the BOQ quantity (with an optional deviation limit) |

For each line the tool works out the **admissible quantity** (the lowest of claimed, measured and remaining BOQ quantity), pays it at the **BOQ rate**, and reports the **saving**.

## Demo result (sample bill)

```
Lines checked : 15  |  Flagged: 5 (33.3%)
Claimed       : Rs 11,995,250.00
Admissible    : Rs 11,350,650.00
Saving        : Rs 644,600.00 (5.37%)

  [1.2] Rs    33,600.00  Claimed qty exceeds measured qty by 140.00
  [2.2] Rs    48,000.00  Rate mismatch (billed 2,250.00 vs BOQ 2,150.00)
  [4.3] Rs   392,500.00  Cumulative qty 77.00 exceeds BOQ limit 72.00
  [5.2] Rs    26,500.00  Arithmetic error (qty x rate != amount)
  [8.1] Rs   144,000.00  Item not in BOQ (extra item - needs approval)
```

## Quick start

```bash
pip install -r requirements.txt

# Web app (upload your own BOQ and bill, or use the sample)
streamlit run app.py

# Command line, writes an Excel report
python cli.py data/sample_boq.csv data/sample_ra_bill.csv --deviation 0.05

# Tests
pytest -q
```

## Input format

**BOQ** (`CSV` or `XLSX`): `item_no, description, unit, boq_qty, boq_rate`

**RA bill**: `item_no, unit, billed_rate, prev_qty, this_qty, claimed_amount, measured_qty`

`measured_qty` is the quantity verified from drawings or site records. In my own work I use AI tools (Claude, ChatGPT, Gemini) to extract these measurements from drawings, then compare them with the BOQ here.

## Project structure

```
ra_checker/core.py          verification rules and summary
app.py                      Streamlit web app
cli.py                      command-line runner with Excel export
scripts/make_sample_data.py synthetic BOQ and RA bill generator
tests/                      pytest unit tests
```

## Skills shown

Construction billing, BOQ and quantity verification, Python (pandas), data validation, Streamlit, automated testing.

## Author

**Darshan Harish Bhandary** · Procurement Analyst · MBA in Analytics and Data Science
