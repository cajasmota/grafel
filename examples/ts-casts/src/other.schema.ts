import { Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { HydratedDocument } from 'mongoose';

@Schema({ collection: 'others' })
export class Other {
  @Prop() title: string;
}

export type OtherDocument = HydratedDocument<Other>;
export const OtherSchema = SchemaFactory.createForClass(Other);
