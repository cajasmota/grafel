import { SFNClient, StartExecutionCommand } from '@aws-sdk/client-sfn';

const sfn = new SFNClient({});

export const intake = async () => {};
export const audit = async () => {};
export const rowChange = async () => {};
export const fileDrop = async () => {};
export const reserve = async () => {};
export const charge = async () => {};
export const ship = async () => {};
export const refund = async () => {};
export const notify = async () => {};
export const enrich = async () => {};
export const unused = async () => {};
export const traced = async () => {};
export const start = async () => {
  await sfn.send(new StartExecutionCommand({ stateMachineArn: process.env.STATE_MACHINE_ARN }));
};
