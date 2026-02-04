from rest_framework import serializers
from django.db import transaction

from .models import Order, OrderItem
from stores.models import Inventory
from orders.tasks import send_order_confirmation


class OrderItemInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    quantity_requested = serializers.IntegerField(min_value=1)


class OrderCreateSerializer(serializers.Serializer):
    store_id = serializers.IntegerField()
    items = OrderItemInputSerializer(many=True)

    def validate_items(self, value):
        if not value:
            raise serializers.ValidationError(
                "Order must contain at least one item"
            )
        return value

    def create(self, validated_data):
        store_id = validated_data["store_id"]
        items = validated_data["items"]

        with transaction.atomic():
            # Create order
            order = Order.objects.create(
                store_id=store_id,
                status="CONFIRMED"
            )

            for item in items:
                product_id = item["product_id"]
                quantity = item["quantity_requested"]

                # Lock inventory row to prevent race conditions
                inventory = Inventory.objects.select_for_update().get(
                    store_id=store_id,
                    product_id=product_id
                )

                # Inventory validation
                if inventory.quantity < quantity:
                    raise serializers.ValidationError(
                        {
                            "detail": f"Insufficient inventory for product {product_id}"
                        }
                    )

                # Deduct inventory
                inventory.quantity -= quantity
                inventory.save()

                # ✅ FIXED: use quantity_requested (matches model)
                OrderItem.objects.create(
                    order=order,
                    product_id=product_id,
                    quantity_requested=quantity
                )

        # Trigger async task after successful transaction
        send_order_confirmation.delay(order.id)

        return order


class OrderListSerializer(serializers.ModelSerializer):
    total_items = serializers.IntegerField()

    class Meta:
        model = Order
        fields = ['id', 'status', 'created_at', 'total_items']
