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

    def test_delete_warehouse_and_create_another(self):
        """Remove a warehouse and keep IDs unique after subsequent creation."""
        self.client.post("/warehouses", data={"name": "Food", "capacity": "10"})
        self.client.post("/warehouses", data={"name": "Tools", "capacity": "5"})

        response = self.client.post("/warehouses/1/delete")

        self.assertEqual(response.status_code, 302)
        self.assertEqual([item["name"] for item in warehouses], ["Tools"])
        self.assertNotIn(b"Food", self.client.get("/").data)
        self.assertIn(b"Tools", self.client.get("/").data)

        self.client.post("/warehouses", data={"name": "Books", "capacity": "3"})
        self.assertEqual([item["id"] for item in warehouses], [2, 3])

    def test_delete_unknown_warehouse_returns_not_found(self):
        """Return 404 when the requested warehouse does not exist."""
        response = self.client.post("/warehouses/1/delete")
        self.assertEqual(response.status_code, 404)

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
