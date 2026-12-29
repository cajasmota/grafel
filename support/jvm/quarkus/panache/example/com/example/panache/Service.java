package com.example.panache;

import java.util.List;

import io.quarkus.hibernate.reactive.panache.Panache;
import io.smallrye.mutiny.Uni;

public class Service {
    public List<FruitEntity> get() {
        return FruitEntity.listAll();
    }

    public void create(FruitEntity fruit) {
        fruit.persist();
    }

    public FruitEntity find(Long id) {
        return FruitEntity.findById(id);
    }

    public void remove(FruitEntity entity) {
        entity.delete();
    }

    public void deleteById(Long id) {
        FruitEntity.deleteById(id);
    }

    public long count() {
        return FruitEntity.count();
    }

    public List<FruitEntity> repoAll(FruitRepository repo) {
        return repo.listAll();
    }

    public FruitEntity repoFind(FruitRepository repo, Long id) {
        return repo.findById(id);
    }

    public void repoPersist(FruitRepository repo, FruitEntity x) {
        repo.persist(x);
    }

    public void repoDelete(FruitRepository repo, FruitEntity x) {
        repo.delete(x);
    }

    public void repoUpdate(FruitRepository repo, FruitEntity x) {
        repo.update(x);
    }

    public Uni<Void> methodRef(Price price) {
        return Panache.withTransaction(price::persist);
    }

    public Uni<Void> lambdaBody(Price price) {
        return Panache.withTransaction(() -> price.persist());
    }

    public Uni<Void> reactiveChain(Long id) {
        return Price.findById(id).flatMap(price -> price.delete());
    }

    public Uni<Void> reactiveInvoke(Long id) {
        return Price.findById(id).onItem().ifNotNull().invoke(price -> price.delete());
    }

    public Uni<List<Price>> reactiveRepoAll(PriceRepository repo) {
        return repo.listAll();
    }

    public Uni<Void> reactiveRepoPersist(PriceRepository repo, Price price) {
        return repo.persist(price);
    }

    public Uni<Void> reactiveRepoDelete(PriceRepository repo, Price price) {
        return repo.delete(price);
    }

    public Uni<Void> reactiveRepoLambda(PriceRepository repo, Price price) {
        return Panache.withTransaction(() -> repo.persist(price));
    }

    public void repoRef(PriceRepository repo) {
        java.util.function.Consumer<Price> save = repo::persist;
    }

    public Uni<Void> reactiveRepoChain(PriceRepository repo, Long id) {
        return repo.findById(id).flatMap(price -> price.delete());
    }

    public void repoChain(FruitRepository repo, Long id) {
        repo.findById(id).delete();
    }

    public void plain(Plain plain) {
        plain.persist();
    }

    public FruitEntity make() {
        return new FruitEntity();
    }

    public void unknown(UnknownEntity unknown) {
        unknown.persist();
    }

    public Uni<Void> reactiveNestedChain(Long id) {
        return Price.findById(id).flatMap(p -> Price.findById(p.id)).flatMap(p2 -> p2.delete());
    }
}
