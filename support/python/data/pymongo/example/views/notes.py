from pymongo import MongoClient

from core.constants import NOTES
from helper.mongo import Mongo


def _col():
    return Mongo.get_collection(NOTES)


def _named():
    return Mongo.get_named(NOTES)


def show(id):
    return _col().find_one({"_id": id})


def add(d):
    col = Mongo.get_collection("notes")
    col.insert_one(d)


def listed():
    return _named().find({})


def plain(c: MongoClient):
    return c["app"]["users"].find({})


def plain_attr(c: MongoClient):
    db = c["app"]
    return db.users.find()


def joined():
    return _col().aggregate([{"$lookup": {"from": "users", "localField": "user_id", "foreignField": "_id", "as": "u"}}])


def unknown(collection_name):
    return Mongo.get_collection(collection_name).find_one()


def not_a_collection():
    collection = {"notes": 1}
    return collection.find()


def show2():
    return Mongo.find_one("notes", {})


def add2(d):
    return Mongo.insert_one("notes", d)


def update2(f, u):
    return Mongo.update_one("notes", f, u)


def delete2(f):
    return Mongo.delete_many("notes", f)
