from django.urls import path
from .consumers import NoteConsumer

websocket_urlpatterns = [
    path('pulse/', NoteConsumer.as_asgi()),
]
