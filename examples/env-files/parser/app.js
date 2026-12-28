import axios from 'axios';
export const parsed = () => axios.get(`${process.env.PARSED_API}/run`);
export const expanded = () => fetch(`${process.env.PARSED_BASE}/go`);
export const quoted = () => fetch(`${process.env.PARSED_QUOTED}/q`);
export const backtick = () => fetch(`${process.env.PARSED_BACKTICK}/b`);
export const commented = () => fetch(`${process.env.PARSED_COMMENTED}/c`);
export const ignoredKey = () => fetch(`${process.env.PARSED_KEY}/key`);
export const ignoredNum = () => fetch(`${process.env.PARSED_NUM}/num`);
