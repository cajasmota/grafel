from channels.generic.websocket import AsyncWebsocketConsumer


def save_note(text_data):
    return text_data


class NoteConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()

    async def receive(self, text_data):
        save_note(text_data)

    async def receive_json(self, content):
        save_note(content)

    async def disconnect(self, code):
        await self.close()

    async def note_added(self, event):
        await self.send(text_data='x')

    async def trigger(self):
        await self.channel_layer.group_send("user_1", {"type": "note.added"})


class RoomConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()

    async def note_added(self, event):
        await self.send(text_data='room')


class PlainConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
