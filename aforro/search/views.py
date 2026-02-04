from django.db.models import Q, F
from rest_framework.generics import ListAPIView

from products.models import Product
from .serializers import ProductSearchSerializer

from rest_framework.response import Response
from rest_framework.views import APIView
from django.views.decorators.cache import cache_page
from django.utils.decorators import method_decorator

@method_decorator(cache_page(60 * 5), name='dispatch')
class ProductSearchAPIView(ListAPIView):
    serializer_class = ProductSearchSerializer

    def get_queryset(self):
        # Base queryset
        queryset = Product.objects.select_related('category')

        # Query params
        q = self.request.query_params.get('q')
        category = self.request.query_params.get('category')
        min_price = self.request.query_params.get('min_price')
        max_price = self.request.query_params.get('max_price')
        store_id = self.request.query_params.get('store_id')
        in_stock = self.request.query_params.get('in_stock')
        sort = self.request.query_params.get('sort')

        # 🔍 Keyword search
        if q:
            queryset = queryset.filter(
                Q(title__icontains=q) |
                Q(description__icontains=q) |
                Q(category__name__icontains=q)
            )

        # 🎛️ Category filter
        if category:
            queryset = queryset.filter(category__name__iexact=category)

        # 💰 Price range filters
        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        # 🏬 Store-specific inventory logic
        if store_id:
            queryset = queryset.filter(
                inventory__store_id=store_id
            ).annotate(
                inventory_quantity=F('inventory__quantity')
            )

            if in_stock == 'true':
                queryset = queryset.filter(inventory__quantity__gt=0)

        # 🔃 Sorting
        if sort == 'price':
            queryset = queryset.order_by('price')
        elif sort == 'newest':
            queryset = queryset.order_by('-created_at')

        return queryset

class ProductSuggestAPIView(APIView):

    def get(self, request):
        q = request.query_params.get('q', '').strip()

        if len(q) < 3:
            return Response([])

        starts_with = Product.objects.filter(
            title__istartswith=q
        ).values_list('title', flat=True)[:10]

        if len(starts_with) < 10:
            contains = Product.objects.filter(
                title__icontains=q
            ).exclude(
                title__istartswith=q
            ).values_list('title', flat=True)[:10 - len(starts_with)]

            results = list(starts_with) + list(contains)
        else:
            results = list(starts_with)

        return Response(results)
