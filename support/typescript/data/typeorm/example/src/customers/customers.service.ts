import { Injectable } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Customer, CustomerDocument } from './customer.schema';

@Injectable()
export class CustomersService {
  constructor(@InjectModel(Customer.name) private readonly model: Model<CustomerDocument>) {}

  async all() { return this.model.find(); }
  async one() { return this.model.findOne(); }
  async count() { return this.model.countDocuments(); }
  async report() { return this.model.aggregate([]); }
  async has() { return this.model.exists({}); }
  async createOne() { return this.model.create({ name: 'a' }); }
  async insertMany() { return this.model.insertMany([]); }
  async updateOne() { return this.model.updateOne({}, {}); }
  async findAndUpdate() { return this.model.findOneAndUpdate({}, {}); }
  async deleteMany() { return this.model.deleteMany({}); }
  async saveNew() { return new this.model({ name: 'b' }).save(); }
}
