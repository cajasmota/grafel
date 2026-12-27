from rest_framework.viewsets import ModelViewSet, ReadOnlyModelViewSet

from orders.models import Order
from orders.serializers import OrderSerializer


class OrderViewSet(ModelViewSet):
    serializer_class = OrderSerializer
    queryset = Order.objects.filter(status="open")


class ReadOnlyOrderViewSet(ReadOnlyModelViewSet):
    serializer_class = OrderSerializer


class QuerysetOnlyViewSet(ReadOnlyModelViewSet):
    queryset = Order.objects.all()
