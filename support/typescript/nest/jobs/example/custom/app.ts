import { EventEmitterModule } from '@nestjs/event-emitter';

export const registration = EventEmitterModule.forRoot({ wildcard: true, delimiter: ':' });
