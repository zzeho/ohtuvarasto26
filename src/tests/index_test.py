"""Tests for the warehouse web interface."""

import unittest

from index import app, warehouses


class TestWarehouseInterface(unittest.TestCase):
    """Exercise the warehouse interface routes."""

    def setUp(self):
        """Create a clean application client for each test."""
        warehouses.clear()
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_create_and_list_multiple_warehouses(self):
        """Allow creating and viewing more than one warehouse."""
        self.client.post("/warehouses", data={"name": "Food", "capacity": "20"})
        self.client.post("/warehouses", data={"name": "Tools", "capacity": "8"})

        response = self.client.get("/")

        self.assertIn(b"Food", response.data)
        self.assertIn(b"Tools", response.data)
        self.assertEqual(len(warehouses), 2)

    def test_add_and_take_items(self):
        """Update a warehouse's stock through the web forms."""
        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})

        self.client.post("/warehouses/1/add", data={"amount": "7"})
        response = self.client.get("/")
        self.assertIn(b"Stock: 7.0 / 10.0", response.data)

        self.client.post("/warehouses/1/take", data={"amount": "3"})
        response = self.client.get("/")
        self.assertIn(b"Stock: 4.0 / 10.0", response.data)

    def test_stock_operations_respect_capacity_and_available_stock(self):
        """Keep stock within its capacity and available amount."""
        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})

        self.client.post("/warehouses/1/add", data={"amount": "15"})
        self.assertEqual(warehouses[0]["inventory"].saldo, 10)

        self.client.post("/warehouses/1/take", data={"amount": "15"})
        self.assertEqual(warehouses[0]["inventory"].saldo, 0)

    def test_invalid_input_is_rejected(self):
        """Reject invalid capacities and stock quantities."""
        response = self.client.post(
            "/warehouses", data={"name": "Food", "capacity": "-1"}
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(warehouses, [])

        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})
        response = self.client.post("/warehouses/1/add", data={"amount": "0"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(warehouses[0]["inventory"].saldo, 0)


if __name__ == "__main__":
    unittest.main()
