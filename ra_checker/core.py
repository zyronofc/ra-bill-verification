"""Core checks for a Running Account (RA) bill against the BOQ.

Each bill line is compared with the BOQ and with the quantities measured
from drawings / site records. The admissible amount is what should be paid;
the difference from the claimed amount is the saving.
"""
from __future__ import annotations

import pandas as pd

REQUIRED_BOQ_COLS = ["item_no", "description", "unit", "boq_qty", "boq_rate"]
REQUIRED_BILL_COLS = [
    "item_no", "unit", "billed_rate", "prev_qty", "this_qty",
    "claimed_amount", "measured_qty",
]


def _check_columns(df: pd.DataFrame, required: list[str], name: str) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"{name} is missing columns: {', '.join(missing)}")


def verify_bill(
    boq: pd.DataFrame,
    bill: pd.DataFrame,
    deviation_limit: float = 0.0,
    arithmetic_tolerance: float = 1.0,
) -> pd.DataFrame:
    """Verify an RA bill against the BOQ.

    Parameters
    ----------
    boq : BOQ with item_no, description, unit, boq_qty, boq_rate
    bill : RA bill lines with item_no, unit, billed_rate, prev_qty, this_qty,
        claimed_amount, measured_qty (quantity verified from drawings/site)
    deviation_limit : allowed overrun over BOQ quantity, e.g. 0.10 for 10 %
    arithmetic_tolerance : rupees of rounding allowed in qty x rate

    Returns
    -------
    DataFrame with one row per bill line, the issues found, the admissible
    quantity and amount, and the saving.
    """
    _check_columns(boq, REQUIRED_BOQ_COLS, "BOQ")
    _check_columns(bill, REQUIRED_BILL_COLS, "RA bill")

    boq = boq.copy()
    bill = bill.copy()
    boq["item_no"] = boq["item_no"].astype(str).str.strip()
    bill["item_no"] = bill["item_no"].astype(str).str.strip()

    df = bill.merge(
        boq[REQUIRED_BOQ_COLS].rename(columns={"unit": "boq_unit"}),
        on="item_no", how="left", indicator=True,
    )
    num_cols = ["billed_rate", "prev_qty", "this_qty", "claimed_amount",
                "measured_qty", "boq_qty", "boq_rate"]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df[["prev_qty", "this_qty", "measured_qty"]] = df[
        ["prev_qty", "this_qty", "measured_qty"]].fillna(0)

    issues: list[list[str]] = [[] for _ in range(len(df))]
    adm_qty, adm_amt = [], []

    for i, r in df.reset_index(drop=True).iterrows():
        if r["_merge"] == "left_only":
            issues[i].append("Item not in BOQ (extra item - needs approval)")
            adm_qty.append(0.0)
            adm_amt.append(0.0)
            continue

        if str(r["unit"]).strip().lower() != str(r["boq_unit"]).strip().lower():
            issues[i].append(f"Unit mismatch ({r['unit']} vs BOQ {r['boq_unit']})")

        if abs(r["billed_rate"] - r["boq_rate"]) > 0.005:
            issues[i].append(
                f"Rate mismatch (billed {r['billed_rate']:,.2f} vs BOQ {r['boq_rate']:,.2f})")

        if abs(r["this_qty"] * r["billed_rate"] - r["claimed_amount"]) > arithmetic_tolerance:
            issues[i].append("Arithmetic error (qty x rate != amount)")

        if r["this_qty"] > r["measured_qty"] + 1e-9:
            issues[i].append(
                f"Claimed qty exceeds measured qty by {r['this_qty'] - r['measured_qty']:,.2f}")

        cap = r["boq_qty"] * (1 + deviation_limit)
        cum = r["prev_qty"] + r["this_qty"]
        if cum > cap + 1e-9:
            issues[i].append(
                f"Cumulative qty {cum:,.2f} exceeds BOQ limit {cap:,.2f}")

        q = max(0.0, min(r["this_qty"], r["measured_qty"], cap - r["prev_qty"]))
        adm_qty.append(round(q, 3))
        adm_amt.append(round(q * r["boq_rate"], 2))

    df = df.reset_index(drop=True)
    df["admissible_qty"] = adm_qty
    df["admissible_amount"] = adm_amt
    df["saving"] = (df["claimed_amount"].fillna(0) - df["admissible_amount"]).round(2)
    df["issues"] = ["; ".join(x) for x in issues]
    df["status"] = ["OK" if not x else "FLAGGED" for x in issues]

    cols = ["item_no", "description", "unit", "boq_qty", "boq_rate",
            "billed_rate", "prev_qty", "this_qty", "measured_qty",
            "claimed_amount", "admissible_qty", "admissible_amount",
            "saving", "status", "issues"]
    return df[cols]


def summarise(result: pd.DataFrame) -> dict:
    """Headline numbers for a verified bill."""
    claimed = float(result["claimed_amount"].sum())
    admissible = float(result["admissible_amount"].sum())
    flagged = int((result["status"] == "FLAGGED").sum())
    return {
        "lines": int(len(result)),
        "flagged_lines": flagged,
        "error_rate_pct": round(100 * flagged / max(len(result), 1), 1),
        "claimed_amount": round(claimed, 2),
        "admissible_amount": round(admissible, 2),
        "saving": round(claimed - admissible, 2),
        "saving_pct": round(100 * (claimed - admissible) / claimed, 2) if claimed else 0.0,
    }
