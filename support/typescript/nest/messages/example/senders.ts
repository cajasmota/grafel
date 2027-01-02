import { ClientProxy, ClientKafka, ClientGrpc } from '@nestjs/microservices';

export class Sender {
  constructor(private client: ClientProxy, private kafka: ClientKafka, private grpc: ClientGrpc) {}

  ask(data: number[]) {
    return this.client.send({ cmd: 'sum' }, data);
  }

  versionedAsk(data: number[]) {
    return this.kafka.send({ version: 1, op: 'sum' }, data);
  }

  announce() {
    this.client.emit('made', {});
  }

  unknown(pattern: string) {
    this.client.emit(pattern, {});
  }

  grpcLookalike() {
    (this.grpc as ClientGrpc & { send(pattern: string, data: object): void }).send('grpc', {});
  }
}

export function lookalikes(other: { send(p: string): void; emit(p: string): void }) {
  other.send('not a message');
  other.emit('not an event');
  new Set<string>().add('not a queue');
  new Map<string, string>().set('not a queue', 'ignored');
}
