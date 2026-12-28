package com.example.realm;

import io.realm.Realm;
import io.realm.RealmResults;
import java.util.List;

public class TaskService {
    long open(Realm realm) {
        return realm.where(SyncTask.class).count();
    }

    void add(Realm r, String id) {
        r.copyToRealmOrUpdate(new SyncTask());
    }

    void clear(Realm realm) {
        RealmResults<SyncTask> all = realm.where(SyncTask.class).findAll();
        all.deleteAllFromRealm();
    }

    void later(Realm realm) {
        realm.executeTransaction(r -> r.insertOrUpdate(new SyncTask()));
    }

    void store(Realm realm) {
        realm.copyToRealm(new SyncTask());
    }

    void insert(Realm realm) {
        realm.insert(new SyncTask());
    }

    void create(Realm realm) {
        realm.createObject(SyncTask.class);
    }

    void removeAll(Realm realm) {
        realm.delete(SyncTask.class);
    }

    void removeOne(SyncTask task) {
        task.deleteFromRealm();
    }

    void removeFirst(Realm realm) {
        realm.where(SyncTask.class).findFirst().deleteFromRealm();
    }

    void storeAll(Realm realm, List<SyncTask> tasks) {
        realm.copyToRealm(tasks);
    }

    void variableWhere(Realm realm, Class<?> type) {
        realm.where(type).findAll();
    }

    void plainWrite(Realm realm, PlainTask plain) {
        realm.copyToRealm(plain);
    }

    void modelModelQueries(Realm realm) {
        realm.where(ModelTask.class).findAll();
    }

    void clearResources(Asset asset) {
        asset.resources.deleteAllFromRealm();
    }

    void anonymous(Realm realm) {
        realm.executeTransaction(new Realm.Transaction() {
            public void execute(Realm r) {
                r.insert(new SyncTask());
            }
        });
    }
}
