import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Types } from 'mongoose';
import { Cat } from './cats';
import { User } from './users';

@Schema({ collection: 'owners' })
export class Owner {
  @Prop() name: string;
  @Prop({ type: Types.ObjectId, ref: Cat.name }) cat: Cat;
  @Prop({ type: Types.ObjectId, ref: 'Cat' }) mainCat: Cat;
  @Prop({ type: Types.ObjectId, refPath: 'catKind' }) dynamicCat?: Cat;
  @Prop({ type: [Types.ObjectId], ref: 'Cat' }) many: Cat[];
  @Prop({ ref: Cat.name }) namedRef: Cat;
  @Prop({ type: Types.ObjectId, ref: 'Dup' }) dup: any;
  @Prop({ type: [{ type: Types.ObjectId, ref: 'Label' }] }) labels: unknown[];
  @Prop([{ type: Types.ObjectId, ref: 'Label' }]) directList: unknown;
  @Prop({ type: [{ user: { type: Types.ObjectId, ref: User.name }, at: Date }] }) visits: unknown;
  @Prop({ type: { owner: { type: Types.ObjectId, ref: 'User' } } }) details: unknown;
  @Prop({ type: {
    primary: { type: Types.ObjectId, ref: 'User' },
    secondary: [{ type: Types.ObjectId, ref: User.name }],
    label: { type: Types.ObjectId, ref: 'Label' },
    dynamic: { type: Types.ObjectId, ref: 'Cat', refPath: 'kind' },
  } }) mixed: unknown;
  @Prop({ type: { unread: [{ type: Types.ObjectId, ref: () => lookup() }] } }) unknownRef: unknown;
  @Prop({ type: [{ type: Types.ObjectId, ref: 'Missing' }] }) missing: unknown;
  @Prop({ type: [{ type: Types.ObjectId, ref: 'Customer' }], refPath: 'kind' }) kindList: unknown;
  @Prop({ default: { ref: 'Label' }, validate: [{ type: Types.ObjectId, ref: 'Label' }] }) options: unknown;
}
