import { Model } from 'mongoose';

export interface Builder {
  build(): unknown;
}

export function executeAggregation<T>(model: Model<unknown>, builder: Builder): Promise<T[]> {
  return model.aggregate<T>(builder.build()).exec();
}

export function executeUpdate(model: Model<unknown>, filter: unknown, update: unknown) {
  return model.updateMany(filter, update);
}

export function aggregateTwice<T>(model: Model<unknown>, builder: Builder): Promise<T[]> {
  return executeAggregation<T>(model, builder);
}

export function aggregateDeep<T>(model: Model<unknown>, builder: Builder): Promise<T[]> {
  return aggregateTwice<T>(model, builder);
}

export function aggregateTooDeep<T>(model: Model<unknown>, builder: Builder): Promise<T[]> {
  return aggregateDeep<T>(model, builder);
}

export class QueryRunner {
  run<T>(model: Model<unknown>, builder: Builder): Promise<T[]> {
    return model.aggregate<T>(builder.build()).exec();
  }
}
