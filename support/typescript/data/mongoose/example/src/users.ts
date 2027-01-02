import { Schema } from '@nestjs/mongoose';

@Schema({ collection: 'users' })
export class User {}

@Schema({ collection: 'labels' })
export class Label {}
