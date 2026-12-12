from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_business_viability_calculates_break_even_and_payback() -> None:
    response = client.post(
        "/api/v1/business/viability",
        json={
            "business_name": "Bán sản phẩm số",
            "setup_cost": 2_000_000,
            "monthly_fixed_cost": 1_000_000,
            "unit_price": 100_000,
            "variable_cost_per_unit": 20_000,
            "expected_monthly_sales": 30,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["monthly_revenue"] == 3_000_000
    assert body["monthly_total_cost"] == 1_600_000
    assert body["monthly_profit_before_tax"] == 1_400_000
    assert body["break_even_units_per_month"] == 13
    assert body["estimated_payback_months"] == 1.43
    assert body["assumptions_are_user_supplied"] is True
    assert "không đảm bảo lợi nhuận" in body["warning"]


def test_business_viability_returns_no_break_even_when_unit_margin_is_not_positive() -> None:
    response = client.post(
        "/api/v1/business/viability",
        json={
            "business_name": "Kịch bản không khả thi",
            "unit_price": 50_000,
            "variable_cost_per_unit": 60_000,
            "expected_monthly_sales": 10,
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["break_even_units_per_month"] is None
    assert body["monthly_profit_before_tax"] == -100_000
    assert body["estimated_payback_months"] is None


def test_business_viability_rejects_negative_costs() -> None:
    response = client.post(
        "/api/v1/business/viability",
        json={
            "business_name": "Dữ liệu lỗi",
            "monthly_fixed_cost": -1,
            "unit_price": 10_000,
            "expected_monthly_sales": 1,
        },
    )
    assert response.status_code == 422
