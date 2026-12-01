"""
Tests for restocking API endpoints (recommendations and submitted orders).
"""
from datetime import datetime, timedelta

import pytest

import main
from mock_data import demand_forecasts

# Cost of buying every forecast item at its full forecasted quantity
FULL_FORECAST_COST = round(
    sum(f["unit_cost"] * f["forecasted_demand"] for f in demand_forecasts), 2
)


@pytest.fixture(autouse=True)
def clear_restocking_orders():
    """Restocking orders live in module memory; reset them around every test."""
    main.restocking_orders.clear()
    yield
    main.restocking_orders.clear()


class TestRestockRecommendations:
    """Test suite for GET /api/restocking/recommendations."""

    @pytest.mark.parametrize("budget", [0, 500, 10000, 25000, 50000, 75000, 99000])
    def test_total_never_exceeds_budget(self, client, budget):
        """Recommended total must always fit inside the budget."""
        response = client.get(f"/api/restocking/recommendations?budget={budget}")
        assert response.status_code == 200

        data = response.json()
        assert data["total_cost"] <= budget
        assert data["remaining_budget"] == pytest.approx(budget - data["total_cost"], abs=0.01)
        assert data["total_cost"] == pytest.approx(
            sum(line["line_total"] for line in data["lines"]), abs=0.01
        )

    def test_zero_budget_returns_no_lines(self, client):
        """A zero budget recommends nothing."""
        data = client.get("/api/restocking/recommendations?budget=0").json()
        assert data["lines"] == []
        assert data["total_cost"] == 0
        assert data["lead_time_days"] == 0

    def test_full_budget_covers_every_item(self, client):
        """With enough budget, every forecast item is recommended at full quantity."""
        data = client.get(
            f"/api/restocking/recommendations?budget={FULL_FORECAST_COST}"
        ).json()

        assert len(data["lines"]) == len(demand_forecasts)
        forecast_qty = {f["item_sku"]: f["forecasted_demand"] for f in demand_forecasts}
        for line in data["lines"]:
            assert line["quantity"] == forecast_qty[line["sku"]]
            assert line["partial"] is False

    def test_lines_ordered_by_shortfall(self, client):
        """Lines come back with the biggest shortfall first."""
        data = client.get(
            f"/api/restocking/recommendations?budget={FULL_FORECAST_COST}"
        ).json()
        shortfalls = [line["shortfall"] for line in data["lines"]]
        assert shortfalls == sorted(shortfalls, reverse=True)

    def test_mid_budget_has_partial_line(self, client):
        """A budget that doesn't cover an item fully buys part of it."""
        data = client.get("/api/restocking/recommendations?budget=25000").json()
        partial = [line for line in data["lines"] if line["partial"]]
        assert len(partial) >= 1
        for line in partial:
            assert 0 < line["quantity"]

    def test_lead_time_is_slowest_item(self, client):
        """Recommendation lead time equals the longest item lead time."""
        data = client.get("/api/restocking/recommendations?budget=50000").json()
        assert data["lead_time_days"] == max(line["lead_time_days"] for line in data["lines"])

    def test_negative_budget_rejected(self, client):
        """A negative budget fails validation."""
        response = client.get("/api/restocking/recommendations?budget=-1")
        assert response.status_code == 422

    def test_missing_budget_rejected(self, client):
        """The budget parameter is required."""
        response = client.get("/api/restocking/recommendations")
        assert response.status_code == 422


class TestRestockOrders:
    """Test suite for POST/GET /api/restocking/orders."""

    def test_no_orders_initially(self, client):
        """List is empty before anything is submitted."""
        response = client.get("/api/restocking/orders")
        assert response.status_code == 200
        assert response.json() == []

    def test_create_and_list_order(self, client):
        """Submitting a recommendation creates an order that is then listed."""
        rec = client.get("/api/restocking/recommendations?budget=25000").json()
        payload = {
            "budget": 25000,
            "items": [{"sku": l["sku"], "quantity": l["quantity"]} for l in rec["lines"]],
        }

        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 201

        order = response.json()
        assert order["order_number"] == "RST-0001"
        assert order["status"] == "Submitted"
        assert order["total_cost"] == pytest.approx(rec["total_cost"], abs=0.01)
        assert order["lead_time_days"] == rec["lead_time_days"]

        listed = client.get("/api/restocking/orders").json()
        assert len(listed) == 1
        assert listed[0]["id"] == order["id"]

    def test_orders_listed_newest_first(self, client):
        """Most recently submitted order comes first."""
        for _ in range(2):
            client.post("/api/restocking/orders",
                        json={"budget": 1000, "items": [{"sku": "FLT-405", "quantity": 10}]})
        listed = client.get("/api/restocking/orders").json()
        assert [o["order_number"] for o in listed] == ["RST-0002", "RST-0001"]

    def test_lead_time_and_expected_delivery(self, client):
        """Lead time is the slowest item; delivery is order date plus lead time."""
        payload = {
            "budget": 100000,
            "items": [
                {"sku": "FLT-405", "quantity": 10},   # 5 days
                {"sku": "MTR-304", "quantity": 1},    # 28 days
            ],
        }
        order = client.post("/api/restocking/orders", json=payload).json()

        assert order["lead_time_days"] == 28
        order_date = datetime.fromisoformat(order["order_date"])
        expected = datetime.fromisoformat(order["expected_delivery"])
        assert expected - order_date == timedelta(days=28)

    def test_prices_come_from_server(self, client):
        """Extra price fields sent by the client are ignored."""
        payload = {
            "budget": 1000,
            "items": [{"sku": "FLT-405", "quantity": 10, "unit_cost": 0.01}],
        }
        order = client.post("/api/restocking/orders", json=payload).json()
        assert order["items"][0]["unit_cost"] == 8.25
        assert order["total_cost"] == 82.5

    @pytest.mark.parametrize("items", [
        [],
        [{"sku": "NOPE-000", "quantity": 1}],
        [{"sku": "FLT-405", "quantity": 0}],
        [{"sku": "FLT-405", "quantity": -5}],
        [{"sku": "FLT-405", "quantity": 1}, {"sku": "FLT-405", "quantity": 1}],
    ])
    def test_invalid_items_rejected(self, client, items):
        """Empty, unknown, non-positive and duplicate items return 400."""
        response = client.post("/api/restocking/orders", json={"budget": 1000, "items": items})
        assert response.status_code == 400
        assert main.restocking_orders == []

    def test_over_budget_rejected(self, client):
        """Orders costing more than the budget are refused."""
        payload = {"budget": 100, "items": [{"sku": "MTR-304", "quantity": 1}]}  # $445
        response = client.post("/api/restocking/orders", json=payload)
        assert response.status_code == 400
        assert "exceeds budget" in response.json()["detail"]

    def test_restock_orders_do_not_change_sales_orders(self, client):
        """Restocking orders stay out of the customer orders list."""
        before = len(client.get("/api/orders").json())
        client.post("/api/restocking/orders",
                    json={"budget": 1000, "items": [{"sku": "FLT-405", "quantity": 10}]})
        after = len(client.get("/api/orders").json())
        assert before == after
