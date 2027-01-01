package com.example.demo;

import jakarta.persistence.EntityManager;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;

/** An inherited endpoint whose body builds a SQL text. */
public abstract class BaseExport {
    private EntityManager em;

    @GetMapping("/rows")
    public Object rows(@RequestParam("kind") String kind) {
        String sql = "select r.id from export_rows r";
        if (kind != null) { sql += " where r.kind = ?1"; }
        return em.createNativeQuery(sql).getResultList();
    }
}
