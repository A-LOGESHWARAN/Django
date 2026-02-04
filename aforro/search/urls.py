from django.urls import path
from .views import ProductSearchAPIView
from .views import ProductSuggestAPIView

urlpatterns = [
    path('search/products/', ProductSearchAPIView.as_view()),
    path('search/suggest/', ProductSuggestAPIView.as_view()),
]