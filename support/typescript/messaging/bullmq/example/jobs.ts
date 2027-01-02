import { FlowProducer, Queue } from "bullmq";

const mail = new Queue("mail");
const flow = new FlowProducer();

export function bulkMail(data: unknown) {
    return mail.addBulk([{ name: "welcome", data }]);
}

export function flowJob() {
    return new FlowProducer().add({ name: "p", queueName: "parents", children: [
        { name: "c", queueName: "mail", children: [{ name: "g", queueName: "grandchildren" }] },
        { name: "another", queueName: "mail" },
    ] });
}

export function bulkFlows() {
    const children = [{ name: "c", queueName: "mail" }];
    return flow.addBulk([
        { name: "first", queueName: "first-flow", children },
        { name: "second", queueName: "second-flow" },
    ]);
}

export function ignored() {
    const other = { add(job: unknown) {}, addBulk(jobs: unknown[]) {} };
    other.add({ name: "p", queueName: "ignored-add" });
    other.addBulk([{ name: "p", queueName: "ignored-bulk" }]);
}

export function mockJob(id: string) {
    const other = { add(job: unknown) {}, addBulk(jobs: unknown[]) {} };
    const result = mail.getJob(id).then(() => other);
    result.add({ name: "p", queueName: "ignored-job" });
    result.addBulk([{ name: "p", queueName: "ignored-job-bulk" }]);
}
