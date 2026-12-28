import os

from pymongo import MongoClient
from pymongo.collection import Collection

from core.constants import DB


class Mongo:
    _client = None
    _pid = None

    @classmethod
    def get_client(cls):
        if cls._pid != os.getpid():
            cls._client = None
        if cls._client is None:
            cls._client = MongoClient("...")
            cls._pid = os.getpid()
        return cls._client

    @classmethod
    def get_collection(cls, collection_name, db_name=DB):
        client = cls.get_client()
        db = client[db_name]
        collection = db[collection_name]
        if isinstance(collection, Collection):
            collection.insert_one = custom
        return collection

    @classmethod
    def get_named(cls, name):
        return cls.get_collection(name)

    @classmethod
    def find_one(cls, collection_name, query):
        collection = cls.get_collection(collection_name)
        return collection.find_one(query)

    @classmethod
    def insert_one(cls, collection_name, doc):
        collection = cls.get_collection(collection_name)
        return collection.insert_one(doc)

    @classmethod
    def update_one(cls, collection_name, filt, update):
        collection = cls.get_collection(collection_name)
        return collection.update_one(filt, update)

    @classmethod
    def delete_many(cls, collection_name, filt):
        collection = cls.get_collection(collection_name)
        return collection.delete_many(filt)
