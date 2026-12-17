"""Paycheck maths. The browser code in build.py mirrors these formulas
using the same figures from taxdata.py, embedded into each page as JSON.
"""
import math
from taxdata import (FED, SS_WAGE_BASE, SS_RATE, MEDICARE_RATE,
                     ADDL_MEDICARE_RATE, ADDL_MEDICARE_THRESHOLD,
                     CHILD_CREDIT, OTHER_DEP_CREDIT, CREDIT_PHASEOUT,
                     BONUS_FLAT_RATE, BONUS_HIGH_RATE, BONUS_HIGH_THRESHOLD)


def bracket(taxable, brackets):
    tax, prev = 0.0, 0.0
    for top, rate in brackets:
        if taxable > prev:
            tax += (min(taxable, top) - prev) * rate
            prev = top
    return tax


def persons(status, deps):
    return (2 if status == "joint" else 1) + deps


def wi_standard_deduction(income, status):
    """Wisconsin sliding standard deduction, 2026 Form 1-ES schedules."""
    if status == "joint":
        if income <= 29039:
            return 25840.0
        return max(0.0, 25840 - 0.19778 * (income - 29040))
    if status == "head" and income <= 58827:
        if income <= 20119:
            return 18030.0
        return max(0.0, 18030 - 0.22515 * (income - 20120))
    if income <= 20119:
        return 13960.0
    return max(0.0, 13960 - 0.12 * (income - 20120))


def state_tax(state, gross, status="single", k401=0.0, other=0.0, deps=0):
    """Annual state income tax. k401 is the 401(k)/403(b) amount, other is
    Section 125 health premium / HSA / FSA money. Pennsylvania taxes the
    401(k) amount; every other state here starts from federal-style wages.
    """
    kind = state["kind"]
    if kind == "none":
        return 0.0
    wages = max(0.0, gross - k401 - other)
    if kind == "pa":
        return max(0.0, gross - other) * state["rate"]
    if kind == "flat_exempt":
        limit = state.get("exempt_agi_limit", {}).get(status)
        exempt = 0.0 if (limit and wages > limit) else state["exempt"] * persons(status, deps)
        return max(0.0, wages - exempt) * state["rate"]
    if kind == "ohio":
        per = next(amount for cap, amount in state["exempt_tiers"] if wages <= cap)
        balance = wages - per * persons(status, deps)
        if balance <= state["threshold"]:
            return 0.0
        return state["base_tax"] + (balance - state["threshold"]) * state["rate"]
    if kind == "mn":
        ded = state["ded"][status]
        if wages > 244400:  # deduction phases down by up to 80%
            ded *= 1 - 0.8 * min(1.0, (wages - 244400) / (1107750 - 244400))
        taxable = max(0.0, wages - ded - state["dep_exempt"] * deps)
        return bracket(taxable, state["br"][status])
    if kind == "wi":
        ded = wi_standard_deduction(wages, status)
        taxable = max(0.0, wages - ded - state["exempt"] * persons(status, deps))
        return bracket(taxable, state["br"][status])
    if kind == "utah":
        if wages < FED[status]["ded"]:
            return 0.0
        credit = state["credit_rate"] * (FED[status]["ded"] + state["dep_amount"] * deps)
        credit -= state["phaseout_rate"] * max(0.0, wages - state["credit_base"][status])
        return max(0.0, wages * state["rate"] - max(0.0, credit))
    if kind == "nm":
        taxable = max(0.0, wages - FED[status]["ded"])
        return bracket(taxable, state["br"][status])
    return 0.0


def federal_tax(gross, status="single", k401=0.0, other=0.0, children=0,
                other_deps=0, step3_extra=0.0, step4a=0.0, step4b=0.0):
    wages = gross - k401 - other + step4a - step4b
    taxable = max(0.0, wages - FED[status]["ded"])
    tax = bracket(taxable, FED[status]["br"])
    credits = children * CHILD_CREDIT + other_deps * OTHER_DEP_CREDIT
    excess = wages - CREDIT_PHASEOUT[status]
    if excess > 0 and credits:
        credits = max(0.0, credits - math.ceil(excess / 1000) * 50)
    return max(0.0, tax - credits - step3_extra)


def fica(gross, status="single", other=0.0):
    """401(k) money stays in FICA wages. Section 125 / payroll HSA money
    comes out. Returns (social security, medicare incl. additional)."""
    wages = max(0.0, gross - other)
    ss = min(wages, SS_WAGE_BASE) * SS_RATE
    med = wages * MEDICARE_RATE
    med += max(0.0, wages - ADDL_MEDICARE_THRESHOLD[status]) * ADDL_MEDICARE_RATE
    return ss, med


def local_tax(state, option_id, custom_rate, gross, k401=0.0, other=0.0):
    for opt in state.get("local", []):
        if opt["id"] == option_id:
            rate = custom_rate if opt["rate"] is None else opt["rate"]
            base = gross - other - (0.0 if opt.get("k401_taxable") else k401)
            base = max(0.0, base - opt.get("exempt", 0))
            return base * (rate or 0)
    return 0.0


def payroll_items(state, enabled, gross):
    rows = []
    for item in state.get("payroll", []):
        if item["id"] in enabled:
            base = gross if item["cap"] is None else min(gross, item["cap"])
            rows.append((item["label"].split(",")[0], base * item["rate"]))
    return rows


def compute(state, gross=75000.0, status="single", periods=26, k401_pct=0.0,
            other=0.0, children=0, other_deps=0, step3_extra=0.0,
            step4a=0.0, step4b=0.0, step4c=0.0, bonus=0.0,
            bonus_method="flat", local_id="none", local_rate=0.0,
            payroll_on=None):
    if payroll_on is None:
        payroll_on = {i["id"] for i in state.get("payroll", []) if i["default"]}
    deps = children + other_deps
    k401 = gross * k401_pct / 100.0
    fed = federal_tax(gross, status, k401, other, children, other_deps,
                      step3_extra, step4a, step4b) + step4c * periods
    ss, med = fica(gross, status, other)
    st = state_tax(state, gross, status, k401, other, deps)
    loc = local_tax(state, local_id, local_rate, gross, k401, other)
    items = payroll_items(state, payroll_on, gross)
    deductions = k401 + other + fed + ss + med + st + loc + sum(v for _, v in items)
    result = {
        "gross": gross, "k401": k401, "other": other, "federal": fed,
        "social": ss, "medicare": med, "state": st, "local": loc,
        "items": items, "net": gross - deductions, "periods": periods,
    }
    if bonus > 0:
        if bonus_method == "aggregate":
            b_fed = (federal_tax(gross + bonus, status, k401, other, children,
                                 other_deps, step3_extra, step4a, step4b)
                     - federal_tax(gross, status, k401, other, children,
                                   other_deps, step3_extra, step4a, step4b))
        else:
            b_fed = min(bonus, BONUS_HIGH_THRESHOLD) * BONUS_FLAT_RATE
            b_fed += max(0.0, bonus - BONUS_HIGH_THRESHOLD) * BONUS_HIGH_RATE
        ss2, med2 = fica(gross + bonus, status, other)
        b_state = (state_tax(state, gross + bonus, status, k401, other, deps) - st)
        b_local = (local_tax(state, local_id, local_rate, gross + bonus, k401, other) - loc)
        b_items = sum(v for _, v in payroll_items(state, payroll_on, gross + bonus)) \
            - sum(v for _, v in items)
        b_fica = (ss2 - ss) + (med2 - med)
        result["bonus"] = {
            "gross": bonus, "federal": b_fed, "fica": b_fica,
            "state": b_state, "local": b_local, "items": b_items,
            "net": bonus - b_fed - b_fica - b_state - b_local - b_items,
        }
        result["net"] += result["bonus"]["net"]
        result["gross"] += bonus
    result["per_period"] = result["net"] / periods
    result["monthly"] = result["net"] / 12
    result["keep"] = result["net"] / result["gross"] * 100 if result["gross"] else 0
    return result
