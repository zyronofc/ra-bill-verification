"""Command-line runner: python cli.py data/sample_boq.csv data/sample_ra_bill.csv"""
import argparse

import pandas as pd

from ra_checker import summarise, verify_bill


def main() -> None:
    p = argparse.ArgumentParser(description="Verify an RA bill against its BOQ.")
    p.add_argument("boq")
    p.add_argument("bill")
    p.add_argument("--deviation", type=float, default=0.0,
                   help="Allowed overrun over BOQ qty, e.g. 0.1 for 10%%")
    p.add_argument("--out", default="verification_report.xlsx")
    a = p.parse_args()

    res = verify_bill(pd.read_csv(a.boq), pd.read_csv(a.bill), a.deviation)
    s = summarise(res)
    print(f"Lines checked : {s['lines']}  |  Flagged: {s['flagged_lines']} ({s['error_rate_pct']}%)")
    print(f"Claimed       : Rs {s['claimed_amount']:,.2f}")
    print(f"Admissible    : Rs {s['admissible_amount']:,.2f}")
    print(f"Saving        : Rs {s['saving']:,.2f} ({s['saving_pct']}%)\n")
    for _, r in res[res.status == "FLAGGED"].iterrows():
        print(f"  [{r.item_no}] Rs {r.saving:>12,.2f}  {r.issues}")

    with pd.ExcelWriter(a.out) as xw:
        pd.DataFrame([s]).to_excel(xw, sheet_name="Summary", index=False)
        res.to_excel(xw, sheet_name="Line check", index=False)
    print(f"\nReport saved to {a.out}")


if __name__ == "__main__":
    main()
