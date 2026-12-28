from django.urls import path, re_path
from .consumers import NoteConsumer, RoomConsumer

websocket_urlpatterns = [
    re_path(r'^ws/notes/$', NoteConsumer.as_asgi()),
    path('ws/room/<str:name>/', RoomConsumer.as_asgi()),
]
