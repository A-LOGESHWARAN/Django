from django.urls import path
from .views import OrderCreateAPIView
from .views import StoreOrderListAPIView

urlpatterns = [
    path('orders/', OrderCreateAPIView.as_view(), name='create-order'),
    path('stores/<int:store_id>/orders/', StoreOrderListAPIView.as_view()),
]
