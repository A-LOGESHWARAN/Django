from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView
from django.db.models import Count

from .models import Order
from .serializers import OrderCreateSerializer, OrderListSerializer


class OrderCreateAPIView(APIView):
    """
    Create an order with inventory validation.
    Returns 400 if inventory is insufficient.
    """

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = serializer.save()

        return Response(
            {
                "order_id": order.id,
                "status": order.status
            },
            status=status.HTTP_201_CREATED
        )


class StoreOrderListAPIView(ListAPIView):
    """
    List orders for a given store
    """

    serializer_class = OrderListSerializer

    def get_queryset(self):
        store_id = self.kwargs["store_id"]

        return (
            Order.objects
            .filter(store_id=store_id)
            .annotate(total_items=Count("items"))
            .order_by("-created_at")
        )
