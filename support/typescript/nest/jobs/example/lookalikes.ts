import { Cron } from 'other-scheduler';
import { OnEvent } from 'other-events';
import { EventEmitter as NodeEmitter } from 'node:events';
import { Subject } from 'rxjs';
import { Socket } from 'socket.io';

class EventEmitter2 {
  emit(_name: string, _value: unknown) {}
}

export class Lookalikes {
  @Cron('0 1 * * *')
  otherJob() {}

  @OnEvent('other.event')
  otherListener() {}

  ignored(socket: Socket, subject: Subject<unknown>, local: EventEmitter2, node: NodeEmitter, x: unknown) {
    socket.emit('socket.event', x);
    subject.emit('subject.event', x);
    local.emit('local.event', x);
    node.emit('node.event', x);
  }
}
