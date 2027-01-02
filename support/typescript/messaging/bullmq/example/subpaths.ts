import { Queue } from "bullmq/dist/classes";
const importedQueue = new Queue("imported-queue");

export function addFromImport() {
    return importedQueue.add("hello", {});
}

