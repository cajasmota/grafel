class WebSocket {
  constructor(url) { this.url = url; }
}
export function localSocket() { return new WebSocket('wss://api.example.com/ws/notes'); }
