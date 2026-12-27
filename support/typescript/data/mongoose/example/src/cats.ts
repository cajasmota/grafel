import { Injectable } from '@nestjs/common';
import { InjectModel, Prop, Schema, SchemaFactory } from '@nestjs/mongoose';
import { Model } from 'mongoose';

@Schema({ collection: 'cats' })
export class Cat {
  @Prop() name: string;
}

export const CatSchema = SchemaFactory.createForClass(Cat);

@Injectable()
export class CatsService {
  constructor(@InjectModel(Cat.name) private readonly catModel: Model<Cat>) {}

  async add(name: string) {
    return this.catModel.create({ name });
  }

  async rename(id: string, name: string) {
    return this.catModel.findByIdAndUpdate(id, { name });
  }

  async count() {
    return this.catModel.countDocuments();
  }
}
