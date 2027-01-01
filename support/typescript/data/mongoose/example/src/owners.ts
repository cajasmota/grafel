import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Types } from 'mongoose';
import { Cat } from './cats';

@Schema({ collection: 'owners' })
export class Owner {
  @Prop() name: string;
  @Prop({ type: Types.ObjectId, ref: Cat.name }) cat: Cat;
  @Prop({ type: Types.ObjectId, ref: 'Cat' }) mainCat: Cat;
  @Prop({ type: Types.ObjectId, refPath: 'catKind' }) dynamicCat?: Cat;
  @Prop({ type: [Types.ObjectId], ref: 'Cat' }) many: Cat[];
  @Prop({ ref: Cat.name }) namedRef: Cat;
  @Prop({ type: Types.ObjectId, ref: 'Dup' }) dup: any;
}
