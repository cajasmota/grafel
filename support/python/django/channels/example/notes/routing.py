from django.urls import include, path, re_path
from .consumers import NoteConsumer, PlainConsumer, RoomConsumer

websocket_urlpatterns = [
    re_path(r'^ws/notes/$', NoteConsumer.as_asgi()),
    path('ws/room/<str:name>/', RoomConsumer.as_asgi()),
    path('ws/plain/', PlainConsumer.as_asgi()),
    re_path(r'^ws/extra/', include('notes.extra_routing')),
]
