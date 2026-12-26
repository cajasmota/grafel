import { Queue, Worker } from 'bullmq';

const connection = { host: 'localhost' };
export const emailQueue = new Queue('emails', { connection });

export async function enqueueEmail(job: unknown) {
  await emailQueue.add('send', job);
  new Set().add('x');
}

export async function handleEmail(job: unknown) {
  return job;
}

export const emailWorker = new Worker('emails', handleEmail, { connection });
