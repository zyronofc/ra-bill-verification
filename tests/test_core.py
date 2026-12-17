import pandas as pd
import pytest

from ra_checker import summarise, verify_bill

BOQ = pd.DataFrame({
    "item_no": ["1", "2", "3"], "description": ["A", "B", "C"],
    "unit": ["cum", "cum", "MT"], "boq_qty": [100, 50, 10], "boq_rate": [100.0, 200.0, 1000.0],
})


def bill(rows):
    df = pd.DataFrame(rows, columns=["item_no", "unit", "billed_rate", "prev_qty",
                                     "this_qty", "measured_qty"])
    df["claimed_amount"] = df["this_qty"] * df["billed_rate"]
    return df


def test_clean_bill_has_no_saving():
    r = verify_bill(BOQ, bill([("1", "cum", 100, 20, 30, 30)]))
    assert r.status.tolist() == ["OK"]
    assert summarise(r)["saving"] == 0


def test_rate_mismatch_paid_at_boq_rate():
    r = verify_bill(BOQ, bill([("2", "cum", 220, 0, 10, 10)]))
    assert "Rate mismatch" in r.issues[0]
    assert r.saving[0] == pytest.approx(200)


def test_over_measurement_capped():
    r = verify_bill(BOQ, bill([("1", "cum", 100, 0, 30, 25)]))
    assert r.admissible_qty[0] == 25
    assert r.saving[0] == pytest.approx(500)


def test_cumulative_over_boq():
    r = verify_bill(BOQ, bill([("3", "MT", 1000, 8, 4, 4)]))
    assert "exceeds BOQ" in r.issues[0]
    assert r.admissible_qty[0] == 2


def test_deviation_limit_allows_overrun():
    r = verify_bill(BOQ, bill([("3", "MT", 1000, 8, 3, 3)]), deviation_limit=0.10)
    assert r.status[0] == "OK"


def test_extra_item_not_admissible():
    r = verify_bill(BOQ, bill([("9", "cum", 50, 0, 10, 10)]))
    assert "not in BOQ" in r.issues[0]
    assert r.admissible_amount[0] == 0


def test_missing_column_raises():
    with pytest.raises(ValueError):
        verify_bill(BOQ.drop(columns="boq_rate"), bill([("1", "cum", 100, 0, 1, 1)]))
