package com.example.jpa;

import jakarta.persistence.EntityManager;
import java.util.List;

class BillDao {
    private EntityManager em;

    List<HeldInvoice> findOpen() {
        return em.createNamedQuery("HeldInvoice.findAll", HeldInvoice.class).getResultList();
    }

    void closeAll() {
        em.createNamedQuery("HeldInvoice.close").executeUpdate();
    }

    List<HeldInvoice> nativeRead() {
        return em.createNamedQuery("HeldInvoice.nativeRead", HeldInvoice.class).getResultList();
    }

    List<Bill> findBills() {
        return em.createNamedQuery("Bill.findAll", Bill.class).getResultList();
    }

    List<Object> shared() {
        return em.createNamedQuery("shared.find").getResultList();
    }

    List<Object> quoted() {
        return em.createNativeQuery("select * from \"user\" u").getResultList();
    }

    List<Object> missing() {
        return em.createNamedQuery("NoSuch.query").getResultList();
    }
}
