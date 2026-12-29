package com.example.jpa;

import jakarta.persistence.EntityManager;

class EntityDao {
    private EntityManager em;

    Bill find(long id) {
        return em.find(Bill.class, id);
    }

    Bill reference(long id) {
        return em.getReference(Bill.class, id);
    }

    void persist(Bill bill) {
        em.persist(bill);
    }

    void remove(Bill bill) {
        em.remove(bill);
    }

    void removeReference(long id) {
        em.remove(em.getReference(Bill.class, id));
    }

    Bill byName() {
        return em.createNamedQuery("Bill.byName", Bill.class).getSingleResult();
    }

    Bill findAll() {
        return em.createNamedQuery("Bill.findAll", Bill.class).getSingleResult();
    }

    void plain(Plain plain) {
        em.find(Plain.class, 1L);
        em.persist(plain);
        plain.persist(plain);
    }

    void untyped(Object value) {
        em.persist(value);
    }

    void unknown() {
        em.persist(u);
    }
}
