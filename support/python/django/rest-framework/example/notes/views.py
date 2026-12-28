from rest_framework import viewsets
from rest_framework.decorators import action


class NoteViewSet(viewsets.ModelViewSet):
    lookup_value_regex = "[0-9a-f-]{36}"

    @action(
        detail=False,
        methods=["get"],
        url_path=r"entity/(?P<entity>[^/.]+)/(?P<entity_id>[^/.]+)/count",
    )
    def count(self, request, entity=None, entity_id=None):
        return None

    @action(
        detail=False,
        methods=["get"],
        url_path=r"nested/(?P<token>a\)b[()]+c)/count",
    )
    def nested(self, request, token=None):
        return None


def archive(request, year=None):
    return None


def files(request, path=None):
    return None


def ping(request):
    return None
