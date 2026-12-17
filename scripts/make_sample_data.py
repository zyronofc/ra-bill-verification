"""Generate a synthetic BOQ and RA bill for a road + minor irrigation project.

All figures are illustrative and do not represent any real project.
"""
from pathlib import Path

import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data"

boq = pd.DataFrame([
    ("1.1", "Earthwork excavation in all soils incl. disposal up to 50 m", "cum", 12500, 185.00),
    ("1.2", "Filling with approved earth in 150 mm layers, compacted", "cum", 8200, 240.00),
    ("2.1", "Granular sub-base (GSB) Grade I", "cum", 3100, 1650.00),
    ("2.2", "Wet mix macadam (WMM) 250 mm", "cum", 2600, 2150.00),
    ("3.1", "Dense bituminous macadam (DBM) 50 mm", "cum", 900, 9850.00),
    ("3.2", "Bituminous concrete (BC) 30 mm", "cum", 540, 11200.00),
    ("4.1", "PCC M15 for bedding", "cum", 420, 5450.00),
    ("4.2", "RCC M25 for culverts incl. formwork", "cum", 610, 7850.00),
    ("4.3", "HYSD steel reinforcement Fe500", "MT", 72, 78500.00),
    ("5.1", "Random rubble masonry in CM 1:6 for canal lining", "cum", 1350, 4350.00),
    ("5.2", "Cement plaster 12 mm CM 1:4", "sqm", 6400, 265.00),
    ("6.1", "NP3 RCC hume pipe 900 mm dia, laid and jointed", "m", 340, 6150.00),
    ("6.2", "Stone pitching for canal slopes", "cum", 780, 2350.00),
    ("7.1", "Road marking with hot thermoplastic paint", "sqm", 1800, 620.00),
], columns=["item_no", "description", "unit", "boq_qty", "boq_rate"])

# RA bill 6: most lines clean, a handful seeded with typical errors.
bill = pd.DataFrame([
    # item, unit, billed_rate, prev_qty, this_qty, measured_qty
    ("1.1", "cum", 185.00, 9800, 1900, 1900),
    ("1.2", "cum", 240.00, 6100, 1450, 1310),        # over-claim vs measurement
    ("2.1", "cum", 1650.00, 2400, 520, 520),
    ("2.2", "cum", 2250.00, 1900, 480, 480),          # rate mismatch
    ("3.1", "cum", 9850.00, 610, 210, 210),
    ("3.2", "cum", 11200.00, 300, 160, 160),
    ("4.1", "cum", 5450.00, 330, 60, 60),
    ("4.2", "cum", 7850.00, 470, 95, 95),
    ("4.3", "MT", 78500.00, 58, 19, 19),              # cumulative > BOQ
    ("5.1", "cum", 4350.00, 980, 260, 260),
    ("5.2", "sqm", 265.00, 4200, 1300, 1300),
    ("6.1", "m", 6150.00, 250, 60, 60),
    ("6.2", "cum", 2350.00, 540, 140, 140),
    ("7.1", "sqm", 620.00, 0, 950, 950),
    ("8.1", "cum", 3200.00, 0, 45, 45),               # extra item not in BOQ
], columns=["item_no", "unit", "billed_rate", "prev_qty", "this_qty", "measured_qty"])
bill["claimed_amount"] = (bill["this_qty"] * bill["billed_rate"]).round(2)
bill.loc[bill["item_no"] == "5.2", "claimed_amount"] += 26500   # arithmetic slip

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    boq.to_csv(OUT / "sample_boq.csv", index=False)
    bill.to_csv(OUT / "sample_ra_bill.csv", index=False)
    print("Wrote", OUT / "sample_boq.csv", "and", OUT / "sample_ra_bill.csv")
