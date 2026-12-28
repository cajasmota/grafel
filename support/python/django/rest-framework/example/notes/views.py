from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from notes.models import Note
from notes.serializers import AuditSerializer, NoteSerializer, PlainSerializer, TagSerializer


class NoteViewSet(viewsets.ModelViewSet):
    lookup_value_regex = "[0-9a-f-]{36}"
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def create(self, request):
        serializer = NoteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def close(self, request, pk=None):
        note = self.get_object()
        note.closed = True
        note.save()
        return Response(self.get_serializer(note).data)

    def assign(self, request):
        s = self.get_serializer(data=request.data)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)

    def filtered(self, request):
        return self.filter_queryset(self.get_queryset())

    def custom_save(self, request):
        s = AuditSerializer(data=request.data)
        s.is_valid(raise_exception=True)
        s.save()
        return Response(s.data)

    def plain_save(self, request):
        s = PlainSerializer(data=request.data)
        s.save()
        return Response(s.data)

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


class MixedViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return NoteSerializer
        return TagSerializer

    def save_any(self, request):
        s = self.get_serializer(data=request.data)
        s.save()
        return Response(s.data)
