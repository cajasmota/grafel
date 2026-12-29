package com.example.hibernate;

import java.util.List;

import jakarta.persistence.criteria.CriteriaQuery;

import org.hibernate.reactive.mutiny.Mutiny;

import io.smallrye.mutiny.Uni;

public class FruitService {
    Mutiny.SessionFactory sf;
    Session fake;

    Uni<Fruit> get(Long id) {
        return sf.withTransaction((s, t) -> s.find(Fruit.class, id));
    }

    Uni<Fruit> getWithSession(Long id) {
        return sf.withSession(session -> session.find(Fruit.class, id));
    }

    Uni<Void> add(Fruit fruit) {
        return sf.withTransaction((s, t) -> s.persist(fruit));
    }

    Uni<Void> insert(Fruit fruit) {
        return sf.withStatelessSession(s -> s.insert(fruit));
    }

    Uni<Void> removeTransient(Long id) {
        return sf.withTransaction((s, t) -> s.find(Fruit.class, id).call(s::remove));
    }

    Uni<Void> updateStateless(Long id) {
        return sf.withStatelessSession(s -> s.find(Fruit.class, id).call(s::update));
    }

    Uni<Void> deleteStateless(Long id) {
        return sf.withStatelessSession(s -> s.find(Fruit.class, id).call(s::delete));
    }

    Uni<Fruit> getStateless(Long id) {
        return sf.withStatelessSession(s -> s.get(Fruit.class, id));
    }

    Uni<List<Fruit>> querySession() {
        return sf.withSession(s -> s.createQuery("from Fruit", Fruit.class).getResultList());
    }

    Uni<List<Fruit>> queryStateless() {
        return sf.withStatelessSession(s -> s.createQuery("from Fruit", Fruit.class).getResultList());
    }

    Uni<List<Fruit>> named() {
        return sf.withSession(s -> s.createNamedQuery("Fruit.findAll", Fruit.class).getResultList());
    }

    Uni<List<Fruit>> criteria() {
        CriteriaQuery<Fruit> query = sf.getCriteriaBuilder().createQuery(Fruit.class);
        query.from(Fruit.class);
        return sf.withStatelessSession(s -> s.createQuery(query).getResultList());
    }

    Uni<Void> nestedLambda(Long id) {
        return sf.withSession(session -> session.find(Fruit.class, id).invoke(entity -> session.remove(entity)));
    }

    Uni<Fruit> unknown(Long id) {
        return sf.withSession(s -> s.find(Plain.class, id));
    }

    void lookalike(Fruit fruit, Long id) {
        fake.find(Fruit.class, id);
        fake.persist(fruit);
    }
}
