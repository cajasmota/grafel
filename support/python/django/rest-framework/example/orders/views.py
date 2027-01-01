from django.views import View
from rest_framework.decorators import action, api_view
from rest_framework.mixins import ListModelMixin, RetrieveModelMixin
from rest_framework.viewsets import GenericViewSet, ModelViewSet, ReadOnlyModelViewSet


@api_view(["GET", "POST"])
def order_detail(request, id):
    return None


def ping(request):
    return None


class OrderViewSet(ModelViewSet):
    def list(self, request):
        return None

    @action(detail=True, methods=["post"], url_path="send-mail")
    def send_mail(self, request, pk=None):
        return None

    @action(detail=False, methods=["get"], url_path="recent")
    def recent(self, request):
        return None

    @action(detail=False)
    def stats(self, request):
        return None


class ReportViewSet(ReadOnlyModelViewSet):
    lookup_field = "uuid"


class TagViewSet(RetrieveModelMixin, ListModelMixin, GenericViewSet):
    pass


class OrderView(View):
    def get(self, request):
        return None

    def post(self, request):
        return None

    def put(self, request):
        return None

    def patch(self, request):
        return None

    def delete(self, request):
        return None


class BaseItemsViewSet(ModelViewSet):
    http_method_names = ["get", "post"]


class ItemViewSet(BaseItemsViewSet):
    pass
