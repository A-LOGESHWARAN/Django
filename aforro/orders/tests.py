from rest_framework.test import APITestCase
from rest_framework import status

from stores.models import Store, Inventory
from products.models import Product, Category
from orders.models import Order


class OrderAPITestCase(APITestCase):

    def setUp(self):
        # Store
        self.store = Store.objects.create(name="Test Store")

        # Category
        self.category = Category.objects.create(name="Electronics")

        # Products
        self.product1 = Product.objects.create(
            title="iPhone 14",
            price=70000,
            category=self.category
        )

        self.product2 = Product.objects.create(
            title="AirPods",
            price=15000,
            category=self.category
        )

        # Inventory
        self.inventory1 = Inventory.objects.create(
            store=self.store,
            product=self.product1,
            quantity=10
        )

        self.inventory2 = Inventory.objects.create(
            store=self.store,
            product=self.product2,
            quantity=5
        )

    # -------------------------------
    # TEST 1: Successful order
    # -------------------------------
    def test_create_order_success(self):
        payload = {
            "store_id": self.store.id,
            "items": [
                {
                    "product_id": self.product1.id,
                    "quantity_requested": 2
                }
            ]
        }

        response = self.client.post(
            "/api/orders/",
            payload,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "CONFIRMED")

        self.inventory1.refresh_from_db()
        self.assertEqual(self.inventory1.quantity, 8)

    # -------------------------------
    # TEST 2: Insufficient inventory
    # -------------------------------
    def test_create_order_insufficient_inventory(self):
        payload = {
            "store_id": self.store.id,
            "items": [
                {
                    "product_id": self.product1.id,
                    "quantity_requested": 20
                }
            ]
        }

        response = self.client.post(
            "/api/orders/",
            payload,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

        self.inventory1.refresh_from_db()
        self.assertEqual(self.inventory1.quantity, 10)

    # -------------------------------
    # TEST 3: Orders listed by store
    # -------------------------------
    def test_get_orders_by_store(self):
        Order.objects.create(store=self.store, status="CONFIRMED")
        Order.objects.create(store=self.store, status="CONFIRMED")

        response = self.client.get(
            f"/api/stores/{self.store.id}/orders/"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    # -------------------------------
    # TEST 4: Empty items should fail
    # -------------------------------
    def test_create_order_with_empty_items_fails(self):
        payload = {
            "store_id": self.store.id,
            "items": []
        }

        response = self.client.post(
            "/api/orders/",
            payload,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # -------------------------------
    # TEST 5: Multiple items inventory deduction
    # -------------------------------
    def test_create_order_multiple_items_inventory_deducted(self):
        payload = {
            "store_id": self.store.id,
            "items": [
                {
                    "product_id": self.product1.id,
                    "quantity_requested": 3
                },
                {
                    "product_id": self.product2.id,
                    "quantity_requested": 2
                }
            ]
        }

        response = self.client.post(
            "/api/orders/",
            payload,
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["status"], "CONFIRMED")

        # Refresh inventory
        self.inventory1.refresh_from_db()
        self.inventory2.refresh_from_db()

        self.assertEqual(self.inventory1.quantity, 7)  # 10 - 3
        self.assertEqual(self.inventory2.quantity, 3)  # 5 - 2

        order = Order.objects.get(id=response.data["order_id"])
        self.assertEqual(order.items.count(), 2)
