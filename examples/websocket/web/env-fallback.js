export const fromSetting = () => new WebSocket(import.meta.env.VITE_CHAT_WS ?? 'ws://localhost:8000/not-used');
export const fromText = () => new WebSocket(import.meta.env.VITE_ABSENT_WS ?? 'ws://localhost:8000/ws/fallback');
