export const useWebSocket = (url) => { useEffect(() => { const socket = new WebSocket(url); socket.onmessage = e => setVal(e.data); }, [url]); };
