package com.example.jpa;

import jakarta.persistence.EntityManager;
import java.util.List;

class QueryPerson {
    private EntityManager em;

    List<Object> personForEntity() {
        return em.createQuery("SELECT p FROM PersonForEntity p").getResultList();
    }

    List<Object> wrongPersonName() {
        return em.createQuery("SELECT p FROM Person p").getResultList();
    }
}
