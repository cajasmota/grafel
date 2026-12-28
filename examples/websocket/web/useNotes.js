import { useWebSocket } from './useWebSocket';
export const useNotes = () => useWebSocket(`${import.meta.env.VITE_CORE_WS}/notes/?token=${token}`);
