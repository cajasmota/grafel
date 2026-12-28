import { Injectable } from '@nestjs/common';
import { InjectModel } from '@nestjs/mongoose';
import { Model } from 'mongoose';
import { Note, NoteDocument } from './note.schema';
import { Builder, QueryRunner, aggregateDeep, aggregateTooDeep, executeAggregation, executeUpdate } from '../query/executor';

function pipeline(): Builder {
  return { build: () => ({}) };
}

function readConcrete(model: Model<NoteDocument>) {
  return model.find();
}

export type Raw = Record<string, unknown>;

@Injectable()
export class NoteRepository {
  private readonly runner = new QueryRunner();

  constructor(@InjectModel(Note.name) private readonly noteModel: Model<NoteDocument>) {}

  async list(): Promise<Raw[]> {
    return executeAggregation<Raw>(this.noteModel, pipeline());
  }

  async update(filter: unknown, patch: unknown) {
    return executeUpdate(this.noteModel, filter, patch);
  }

  async listWithRunner(): Promise<Raw[]> {
    return this.runner.run<Raw>(this.noteModel, pipeline());
  }

  async listDeep(): Promise<Raw[]> {
    return aggregateDeep<Raw>(this.noteModel, pipeline());
  }

  async listTooDeep(): Promise<Raw[]> {
    return aggregateTooDeep<Raw>(this.noteModel, pipeline());
  }

  async listConcrete() {
    return readConcrete(this.noteModel);
  }

  async listUnknown(model: Model<unknown>) {
    return executeAggregation(model, pipeline());
  }
}
