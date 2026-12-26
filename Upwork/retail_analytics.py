"""Retail order and inventory analytics on fictional sample data.

No external API, database or private customer information is required.
Run: python3 retail_analytics.py
Tests: python3 retail_analytics.py --self-test
"""
from __future__ import annotations

import argparse
import json
import unittest
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    name: str
    category: str
    price: Decimal
    stock_on_hand: int
    reorder_point: int


@dataclass(frozen=True)
class Order:
    order_id: str
    day: date
    sku: str
    quantity: int
    status: str


D = Decimal
PRODUCTS = {
    "R01": Product("Notebook", "Stationery", D("12.00"), 28, 12),
    "R02": Product("Desk lamp", "Home goods", D("38.00"), 9, 10),
    "R03": Product("Water bottle", "Accessories", D("24.00"), 35, 15),
    "R04": Product("Backpack", "Accessories", D("58.00"), 8, 10),
}

# One row per synthetic order; these are prices before tax/shipping.
ORDERS = [
    Order("O001", date(2026, 1, 1), "R01", 5, "fulfilled"),
    Order("O002", date(2026, 1, 1), "R02", 2, "fulfilled"),
    Order("O003", date(2026, 1, 2), "R03", 4, "fulfilled"),
    Order("O004", date(2026, 1, 2), "R04", 2, "fulfilled"),
    Order("O005", date(2026, 1, 3), "R01", 3, "fulfilled"),
    Order("O006", date(2026, 1, 3), "R04", 1, "cancelled"),
    Order("O007", date(2026, 1, 4), "R02", 3, "fulfilled"),
    Order("O008", date(2026, 1, 4), "R03", 6, "fulfilled"),
    Order("O009", date(2026, 1, 5), "R01", 2, "fulfilled"),
    Order("O010", date(2026, 1, 5), "R04", 3, "fulfilled"),
    Order("O011", date(2026, 1, 6), "R02", 1, "fulfilled"),
    Order("O012", date(2026, 1, 6), "R03", 2, "pending"),
    Order("O009", date(2026, 1, 5), "R01", 2, "fulfilled"),  # exact duplicate
]


def summarize(orders: list[Order], products: dict[str, Product]) -> dict:
    """Deduplicate exact orders; reject conflicts, invalid quantities and unknown SKUs.

    Revenue includes only fulfilled orders. Inventory is a current snapshot,
    not derived from the historical sample transactions.
    """
    seen: dict[str, Order] = {}
    by_category: dict[str, Decimal] = defaultdict(lambda: D("0.00"))
    by_day: dict[str, Decimal] = defaultdict(lambda: D("0.00"))
    total = D("0.00")
    fulfilled = units = duplicates = 0
    for order in orders:
        if order.sku not in products or type(order.quantity) is not int or order.quantity <= 0:
            raise ValueError(f"Invalid product or quantity: {order.order_id}")
        if order.status not in {"fulfilled", "pending", "cancelled"}:
            raise ValueError(f"Unknown status: {order.order_id}")
        if order.order_id in seen:
            if seen[order.order_id] != order:
                raise ValueError(f"Conflicting duplicate: {order.order_id}")
            duplicates += 1
            continue
        seen[order.order_id] = order
        if order.status != "fulfilled":
            continue
        product = products[order.sku]
        revenue = product.price * order.quantity
        total += revenue
        fulfilled += 1
        units += order.quantity
        by_category[product.category] += revenue
        by_day[order.day.isoformat()] += revenue
    low_stock = [
        {"sku": sku, "name": product.name, "on_hand": product.stock_on_hand,
         "reorder_point": product.reorder_point}
        for sku, product in sorted(products.items())
        if product.stock_on_hand <= product.reorder_point
    ]
    money = lambda amount: str(amount.quantize(D("0.01")))
    return {
        "currency": "USD",
        "unique_orders": len(seen),
        "duplicates_ignored": duplicates,
        "fulfilled_orders": fulfilled,
        "excluded_pending_or_cancelled": len(seen) - fulfilled,
        "units_sold": units,
        "fulfilled_revenue": money(total),
        "average_order_value": money(total / fulfilled if fulfilled else D(0)),
        "revenue_by_category": {key: money(val) for key, val in sorted(by_category.items())},
        "revenue_by_day": {key: money(val) for key, val in sorted(by_day.items())},
        "reorder_alerts": low_stock,
    }


class RetailTests(unittest.TestCase):
    def test_expected_metrics(self):
        result = summarize(ORDERS, PRODUCTS)
        self.assertEqual(result["unique_orders"], 12)
        self.assertEqual(result["duplicates_ignored"], 1)
        self.assertEqual(result["fulfilled_orders"], 10)
        self.assertEqual(result["excluded_pending_or_cancelled"], 2)
        self.assertEqual(result["units_sold"], 31)
        self.assertEqual(result["fulfilled_revenue"], "878.00")
        self.assertEqual(result["average_order_value"], "87.80")
        self.assertEqual(result["revenue_by_category"], {
            "Accessories": "530.00", "Home goods": "228.00", "Stationery": "120.00"
        })
        self.assertEqual([r["sku"] for r in result["reorder_alerts"]], ["R02", "R04"])

    def test_conflicting_duplicate(self):
        bad = ORDERS + [Order("O009", date(2026, 1, 5), "R01", 99, "fulfilled")]
        with self.assertRaisesRegex(ValueError, "Conflicting duplicate"):
            summarize(bad, PRODUCTS)

    def test_invalid_input(self):
        for sku, quantity, status in [("missing", 1, "fulfilled"), ("R01", 0, "fulfilled"),
                                      ("R01", 1, "unknown")]:
            with self.assertRaises(ValueError):
                summarize([Order("X", date(2026, 1, 1), sku, quantity, status)], PRODUCTS)

    def test_empty_orders(self):
        result = summarize([], PRODUCTS)
        self.assertEqual(result["fulfilled_orders"], 0)
        self.assertEqual(result["fulfilled_revenue"], "0.00")
        self.assertEqual(result["average_order_value"], "0.00")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="Run the synthetic-data tests")
    args = parser.parse_args()
    if args.self_test:
        suite = unittest.defaultTestLoader.loadTestsFromTestCase(RetailTests)
        result = unittest.TextTestRunner(verbosity=2).run(suite)
        return 0 if result.wasSuccessful() else 1
    print(json.dumps(summarize(ORDERS, PRODUCTS), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
