import { Schema } from '@nestjs/mongoose';

@Schema({ collection: 'dups' })
export class Dup {
  id: string;
}
