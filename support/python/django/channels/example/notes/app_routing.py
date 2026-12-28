from channels.routing import URLRouter
from django.urls import path
from .consumers import NoteConsumer, RoomConsumer

notes_routes = [
    path('ws/notes-alias/', NoteConsumer.as_asgi()),
]
room_routes = [
    path('ws/room-alias/', RoomConsumer.as_asgi()),
]
application = URLRouter(notes_routes + room_routes)
