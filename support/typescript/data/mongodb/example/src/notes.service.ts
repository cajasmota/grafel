import { InjectConnection, InjectModel } from '@nestjs/mongoose';
import { Connection, Model } from 'mongoose';
import { Db, MongoClient } from 'mongodb';
import { NOTES } from './constants';

export interface NoteDocument {
  _id: string;
}

export class Note {}

export class NotesService {
  constructor(
    @InjectConnection() private readonly connection: Connection,
    @InjectModel(Note.name) private readonly model: Model<NoteDocument>,
  ) {}

  private requireDb() {
    const db = this.connection.db;
    if (!db) throw new Error('no db');
    return db;
  }

  one(id: string) {
    const col = this.model.db.collection('notes');
    return col.findOne({ _id: id });
  }

  set(id: string) {
    const db = this.requireDb();
    return db.collection<NoteDocument>(NOTES).updateOne({ _id: id }, {});
  }

  plain(url: string) {
    return new MongoClient(url).db('x').collection('notes').insertOne({});
  }

  removeAll() {
    return this.connection.db!.collection('notes').deleteMany({});
  }

  byName(name: string) {
    return this.model.db.collection(name).findOne({});
  }

  viaParam() {
    return this.byName('notes');
  }

  getCollection(name: string) {
    return this.model.db.collection(name);
  }

  viaHelper() {
    return this.getCollection(NOTES).aggregate([]);
  }

  direct(db: Db) {
    return db.collection('notes').countDocuments();
  }

  notACollection() {
    return ledger.collection('notes').findOne({});
  }
}

const ledger = {
  collection(name: string) {
    return { findOne(q: unknown) { return q; } };
  },
};
