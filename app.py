"""Streamlit app: upload a BOQ and an RA bill, get a verification report."""
import io
from pathlib import Path

import pandas as pd
import streamlit as st

from ra_checker import REQUIRED_BILL_COLS, REQUIRED_BOQ_COLS, summarise, verify_bill

DATA = Path(__file__).parent / "data"

st.set_page_config(page_title="RA Bill Verification", layout="wide")
st.title("RA Bill Verification Tool")
st.caption("Checks a Running Account bill against the BOQ and measured quantities, "
           "flags errors and calculates the admissible amount.")

with st.sidebar:
    st.header("Inputs")
    boq_file = st.file_uploader("BOQ (CSV/XLSX)", type=["csv", "xlsx"])
    bill_file = st.file_uploader("RA bill (CSV/XLSX)", type=["csv", "xlsx"])
    deviation = st.slider("Allowed deviation over BOQ qty (%)", 0, 25, 0) / 100
    st.markdown("**BOQ columns:** " + ", ".join(REQUIRED_BOQ_COLS))
    st.markdown("**Bill columns:** " + ", ".join(REQUIRED_BILL_COLS))


def read(f):
    return pd.read_excel(f) if f.name.endswith(".xlsx") else pd.read_csv(f)


if boq_file and bill_file:
    boq, bill = read(boq_file), read(bill_file)
else:
    st.info("No files uploaded - showing the built-in sample project.")
    boq, bill = pd.read_csv(DATA / "sample_boq.csv"), pd.read_csv(DATA / "sample_ra_bill.csv")

try:
    res = verify_bill(boq, bill, deviation)
except ValueError as e:
    st.error(str(e))
    st.stop()

s = summarise(res)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Lines flagged", f"{s['flagged_lines']} / {s['lines']}", f"{s['error_rate_pct']}%")
c2.metric("Claimed", f"Rs {s['claimed_amount']:,.0f}")
c3.metric("Admissible", f"Rs {s['admissible_amount']:,.0f}")
c4.metric("Saving", f"Rs {s['saving']:,.0f}", f"{s['saving_pct']}%")

st.subheader("Flagged lines")
flagged = res[res.status == "FLAGGED"]
st.dataframe(flagged[["item_no", "description", "claimed_amount",
                      "admissible_amount", "saving", "issues"]],
             width="stretch", hide_index=True)

st.subheader("Saving by item")
st.bar_chart(flagged.set_index("item_no")["saving"])

with st.expander("Full line-by-line check"):
    st.dataframe(res, width="stretch", hide_index=True)

buf = io.BytesIO()
with pd.ExcelWriter(buf) as xw:
    pd.DataFrame([s]).to_excel(xw, sheet_name="Summary", index=False)
    res.to_excel(xw, sheet_name="Line check", index=False)
st.download_button("Download Excel report", buf.getvalue(), "ra_bill_verification.xlsx")
