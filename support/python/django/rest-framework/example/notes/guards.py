from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin
from django.views.generic import ListView
from rest_framework import serializers, viewsets
from rest_framework.decorators import action, permission_classes
from rest_framework.permissions import AllowAny, IsAdminUser, IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.views import APIView

from core.permissions_config import DEFAULT_VIEWSET_ACTIONS, IMPORTED_UNKNOWN_ACTIONS
from notes.models import Note
from notes.serializers import NoteSerializer, PlainSerializer, TagSerializer

PAGES = {"USERS": "users"}


class PagePermission:
    def __init__(self, page):
        self.page = page


class ActionPermission:
    pass


class GuardedViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    @permission_classes([IsAdminUser])
    def create(self, request):
        return None

    def list(self, request):
        return None


class ConditionalViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list":
            return [IsAdminUser()]
        return [IsAuthenticated()]


class StandardPermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list":
            permission_classes = [IsAuthenticated]
        elif self.action == "retrieve":
            permission_classes = [IsAuthenticated, PagePermission(PAGES["USERS"])]
        else:
            permission_classes = [IsAdminUser]
        return [permission() for permission in permission_classes]


class RetrievePermissionViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "retrieve":
            return super().get_permissions()
        return [IsAuthenticated()]


class EmptyPermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = TagSerializer
    permission_classes = []


class SuperPermissionViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list":
            return [IsAdminUser()]
        return super().get_permissions()


class ChoiceViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()

    def get_serializer_class(self):
        if self.request.method == "POST":
            return NoteSerializer
        return TagSerializer


class ExternalSerializerViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = serializers.Serializer


class MisleadingViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list":
            return [AllowAny()]
        if self.request.method == "GET":
            return [IsAuthenticated()]
        return [IsAdminUser()]


class ConstantViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "export":
            permission_classes = [AllowAny]
            return [permission() for permission in permission_classes]
        if self.action in DEFAULT_VIEWSET_ACTIONS:
            permission_classes = [IsAuthenticated, PagePermission(PAGES["USERS"])]
        else:
            permission_classes = [IsAuthenticated, ActionPermission]
        return [permission() for permission in permission_classes]

    @action(detail=False, methods=["get"])
    def export(self, request):
        return None


class UnknownConstantViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list":
            permission_classes = [AllowAny]
            return [permission() for permission in permission_classes]
        if self.action in IMPORTED_UNKNOWN_ACTIONS:
            permission_classes = [IsAuthenticated]
        else:
            permission_classes = [IsAdminUser]
        return [permission() for permission in permission_classes]


class OrderedViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list":
            permission_classes = [AllowAny]
            return [permission() for permission in permission_classes]
        if self.action == "retrieve":
            permission_classes = [IsAdminUser]
        if self.action in DEFAULT_VIEWSET_ACTIONS:
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]


class ListCompareViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == ["list", "retrieve"]:
            return [AllowAny()]
        elif self.action == "list":
            return [IsAuthenticated()]
        else:
            return [IsAdminUser()]


class PlainAPIView(APIView):
    def post(self, request):
        s = PlainSerializer(data=request.data)
        s.is_valid()
        return Response(s.data)

    def get(self, request):
        s = PlainSerializer()
        return Response(s.data)


class SecretListView(LoginRequiredMixin, ListView):
    pass


class SecretCreateView(PermissionRequiredMixin, ListView):
    permission_required = "notes.add_note"


@login_required
def guarded_fn(request):
    return None


@permission_required("notes.view_note")
def perm_fn(request):
    return None


class AndNeverViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list" and self.action == "retrieve":
            return [IsAdminUser()]
        return [IsAuthenticated()]


class AndOtherViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteSerializer

    def get_permissions(self):
        if self.action == "list" and self.is_staff:
            return [IsAdminUser()]
        return [IsAuthenticated()]
