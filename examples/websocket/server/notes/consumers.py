from channels.generic.websocket import AsyncWebsocketConsumer


class NoteConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()

    async def receive(self, text_data):
        save_note(text_data)

    async def disconnect(self, code):
        await self.close()


def save_note(text_data):
    return text_data


class RoomConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
