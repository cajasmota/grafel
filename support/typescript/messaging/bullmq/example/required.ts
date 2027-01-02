const { Queue: RequiredQueue } = require("bullmq/dist/cjs/classes");
const requiredQueue = new RequiredQueue("required-queue");

export function addFromRequire() {
    return requiredQueue.add("hello", {});
}

const bull = require("bullmq/dist/cjs/classes");
const qualifiedQueue = new bull.Queue("qualified-queue");

export function addFromNamespace() {
    return qualifiedQueue.add("hello", {});
}
