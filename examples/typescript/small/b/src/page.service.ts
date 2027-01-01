import { Injectable } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Page, PageDocument } from './page.schema';
import { Other } from './other.schema';
import { Client } from './client';

type AnyModel = Model<any>;

@Injectable()
export class PageService {
  constructor(@InjectModel(Page.name) private readonly pageModel: Model<PageDocument>) {}

  async mark(id: string) {
    const m = this.pageModel as AnyModel;
    await m.updateMany({ id }, { $set: { done: true } }).exec();
  }

  async one(id: string) {
    return (this.pageModel as unknown as AnyModel).findOne({ id });
  }

  async raw() {
    return (this.pageModel as any).find();
  }

  async angle() {
    const m = <any>this.pageModel;
    return m.find();
  }

  async bang() {
    return this.pageModel!.find();
  }

  async looseUnknown() {
    const m = this.pageModel as Model<unknown>;
    return m.find();
  }

  async looseNever() {
    const m = this.pageModel as Model<never>;
    return m.find();
  }

  async asClient() {
    const c = this.pageModel as unknown as Client;
    return c.ping();
  }

  async asOther(id: string) {
    const m = this.pageModel as Model<Other>;
    return m.findOne({ id });
  }

  async fromUnknown(value: unknown) {
    const m = value as Model<any>;
    return m.find({});
  }

  async parsed(text: string) {
    return JSON.parse(text) as any;
  }
}
