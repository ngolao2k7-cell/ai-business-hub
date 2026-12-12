"""Transparent business scenario calculations from user-provided assumptions."""

from math import ceil


def calculate_viability(
    *,
    setup_cost: float,
    monthly_fixed_cost: float,
    unit_price: float,
    variable_cost_per_unit: float,
    expected_monthly_sales: int,
) -> dict[str, float | int | None]:
    revenue = unit_price * expected_monthly_sales
    total_cost = monthly_fixed_cost + variable_cost_per_unit * expected_monthly_sales
    profit = revenue - total_cost
    contribution = unit_price - variable_cost_per_unit
    break_even = ceil(monthly_fixed_cost / contribution) if contribution > 0 else None
    payback = setup_cost / profit if profit > 0 and setup_cost > 0 else None
    return {
        "monthly_revenue": round(revenue, 2),
        "monthly_total_cost": round(total_cost, 2),
        "monthly_profit_before_tax": round(profit, 2),
        "contribution_per_unit": round(contribution, 2),
        "break_even_units_per_month": break_even,
        "estimated_payback_months": round(payback, 2) if payback is not None else None,
    }
