// case 41: a class named Queue that has nothing to do with CDK.
export class Queue {
  private readonly writers: unknown[] = [];

  constructor(readonly owner: unknown, readonly name: string) {}

  grantSendMessages(writer: unknown): void {
    this.writers.push(writer);
  }
}
