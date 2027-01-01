

import javax.persistence.EntityManager;

public class ManyBranches {
    private EntityManager em;

    /** More pairs of branches than are kept: no table may be lost. */
    public void count(boolean owner, boolean tag, boolean mark) {
        em.createNativeQuery(build(owner, tag, mark)).getSingleResult();
    }

    private String build(boolean owner, boolean tag, boolean mark) {
        String s = "select count(*) from mb_parts p ";
        if (owner) { s += " inner join mb_owners o on o.id = p.owner_id "; }
        if (tag) { s += " inner join mb_tags g on g.part_id = p.id "; } else { s += " left join mb_marks m on m.part_id = p.id "; }
        s += where(owner, tag, mark);
        return s;
    }

    private String where(boolean owner, boolean tag, boolean mark) {
        String q = " where p.tenant = :t ";
        if (owner) { q += clause(3); }
        if (tag && !mark) { q += " and p.a = 1 "; } else if (mark) { q += " and p.a = 2 "; }
        if (mark) { q += " and exists (select 1 from mb_rights r where r.part_id = p.id) "; }
        return q;
    }

    private String clause(int n) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < n; i++) { b.append(i); }
        return b.toString();
    }
}
