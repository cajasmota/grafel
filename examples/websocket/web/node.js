import WebSocket, { WebSocketServer } from 'ws';
export function nodeClient(url) { return new WebSocket(url); }
export function nodeNotes() { return nodeClient('wss://api.example.com/ws/notes'); }
export function server() { return new WebSocketServer({ port: 8080 }); }
