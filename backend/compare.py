"""An electricity bill without solar and with it, month by month."""

from backend.numbers import (
    ELECTRICITY_TAX,
    FIXED_CHARGE_PER_KW,
    MONTHLY_UNITS_PER_KW,
    PENSION_SURCHARGE,
    RETAIL_RATE,
    SURPLUS_RATE,
)


def bill_lines(units, load_kw):
    """The lines of a BESCOM home bill for the units bought."""
    energy = units * RETAIL_RATE
    return {
        "Energy charge": energy,
        "Fixed charge": load_kw * FIXED_CHARGE_PER_KW,
        "Pension surcharge": units * PENSION_SURCHARGE,
        "Electricity tax": energy * ELECTRICITY_TAX,
    }


def one_month(units_needed, made, load_kw):
    """One month, when the panels make `made` units.

    Solar units are used first. Left-over units earn a credit, so a bill below
    zero means BESCOM pays.
    """
    bought = max(units_needed - made, 0)
    left_over = max(made - units_needed, 0)
    credit = left_over * SURPLUS_RATE
    return {
        "made": made,
        "bought_without": units_needed,
        "bought_with": bought,
        "left_over": left_over,
        "credit": credit,
        "bill_without": sum(bill_lines(units_needed, load_kw).values()),
        "bill_with": sum(bill_lines(bought, load_kw).values()) - credit,
    }


def twelve_months(units_needed, kw, load_kw):
    """January to December, with the same use every month."""
    return [one_month(units_needed, kw * units_per_kw, load_kw) for units_per_kw in MONTHLY_UNITS_PER_KW]


def compare(units_needed, kw, load_kw):
    """The average of the twelve months."""
    months = twelve_months(units_needed, kw, load_kw)
    return {key: sum(month[key] for month in months) / 12 for key in months[0]}
