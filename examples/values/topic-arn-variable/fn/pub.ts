import { Bus } from './bus';
const bus = new Bus(process.env.TOPIC_ARN!);
export async function handler(e: any) { await bus.emit('x'); }
