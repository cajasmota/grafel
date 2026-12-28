import ReconnectingWebSocket from 'reconnecting-websocket';
export function reconnect(url) { return new ReconnectingWebSocket(url); }
export function reconnectNotes() { return reconnect('wss://api.example.com/ws/notes'); }
