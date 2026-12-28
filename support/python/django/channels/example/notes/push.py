from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

EVENT = "note_added"


def push(user):
    layer = get_channel_layer()
    async_to_sync(layer.group_send)(f"user_{user.id}", {"type": "note_added", "note": 1})


async def push2(layer_name):
    await get_channel_layer().group_send(layer_name, {"type": "note.added"})


def push_const(user):
    layer = get_channel_layer()
    async_to_sync(layer.group_send)(f"user_{user.id}", {"type": EVENT})


def push_unknown(kind):
    layer = get_channel_layer()
    async_to_sync(layer.group_send)("user_1", {"type": kind})


def push_none():
    layer = get_channel_layer()
    async_to_sync(layer.group_send)("user_1", {"type": "not_a_handler"})
