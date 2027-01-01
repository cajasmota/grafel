from django.conf import settings
from django.views.generic import ListView, CreateView, FormView
from other.views import ListView as OtherListView
from rest_framework import generics

from notes.models import Note


class Items(generics.ListCreateAPIView):
    queryset = Note.objects.all()


class OwnBaseItems(generics.ListAPIView):
    def get(self, request):
        return None


class ChildItems(OwnBaseItems):
    pass


class GetMixin:
    def get(self, request):
        return None


class MixedItems(GetMixin, generics.ListCreateAPIView):
    queryset = Note.objects.all()


class ReadOnlyItems(generics.ListCreateAPIView):
    queryset = Note.objects.all()
    http_method_names = ["get"]


class DynamicItems(generics.ListCreateAPIView):
    queryset = Note.objects.all()
    http_method_names = settings.HTTP_METHODS


class PageListView(ListView):
    pass


class PageCreateView(CreateView):
    http_method_names = ["get"]


class OtherPageView(OtherListView):
    pass


class PageFormView(FormView):
    pass
