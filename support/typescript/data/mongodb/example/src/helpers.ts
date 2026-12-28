import { Db } from 'mongodb';
import { NOTES } from './constants';

export function findIn(db: Db, name: string) {
  return db.collection(name).findOne({});
}

export function findNotes(db: Db) {
  return findIn(db, NOTES);
}

export function chainOne(db: Db, name: string) {
  return db.collection(name).updateOne({}, {});
}

export function chainTwo(db: Db, name: string) {
  return chainOne(db, name);
}

export function chainThree(db: Db, name: string) {
  return chainTwo(db, name);
}

export function callChainThree(db: Db) {
  return chainThree(db, 'notes');
}

export function unknownName(db: Db, name: string) {
  return db.collection(name).findOne({});
}
