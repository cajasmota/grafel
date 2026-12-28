package com.example.jdbc;

import jakarta.persistence.EntityManager;
import java.util.Map;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;

public class ClaimDao {
    private static final String INSERT_SQL =
        "insert into billing.claim_log (id) select id from claim_audit";
    private static final String SELECT_SQL = """
        select a.* from billing.claim_audit a
        inner join claim_log l on l.id = a.id
        """;

    private final JdbcTemplate jdbcTemplate;
    private final NamedParameterJdbcTemplate named;
    private final EntityManager em;

    public ClaimDao(JdbcTemplate jdbcTemplate, NamedParameterJdbcTemplate named, EntityManager em) {
        this.jdbcTemplate = jdbcTemplate;
        this.named = named;
        this.em = em;
    }

    public void insert(String id) {
        jdbcTemplate.update(INSERT_SQL, id);
    }

    public void audit() {
        jdbcTemplate.query(SELECT_SQL, (rs, n) -> null);
    }

    public void namedRead(String status) {
        named.query("select * from orders where status = :status", Map.of("status", status));
    }

    public void delete() {
        em.createNativeQuery("delete from claim_log where id = ?1").executeUpdate();
    }

    public void nativeRead() {
        em.createNativeQuery("select a.id from billing.claim_audit a join claim_log l on l.id = a.id").getResultList();
    }

    public void unknown(String table) {
        jdbcTemplate.query("select * from " + table, (rs, n) -> null);
    }
}
