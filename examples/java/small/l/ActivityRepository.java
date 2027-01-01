import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;

public class ActivityRepository {
    private EntityManager em;

    Query find(boolean all) {
        String select = buildSelect(all);
        String from = buildFrom(all);
        String f = select + from + " order by 1";
        return em.createNativeQuery(f);
    }

    private String buildSelect(boolean all) {
        String q = "select a.id";
        if (all) { q += ", s.name"; }
        return q;
    }

    private String buildFrom(boolean all) {
        String f = " from activities a inner join contacts c on a.cid = c.id";
        if (all) { f += " left join employee_info e on e.cid = c.id"; }
        return f;
    }

    int remove() {
        StringBuilder q = new StringBuilder();
        q.append("update activities a ");
        q.append("set is_deleted = true");
        return em.createNativeQuery(q.toString()).executeUpdate();
    }

    Query allRows(boolean all) {
        return em.createNativeQuery(Sql.all(all));
    }

    Query replaced(String id) {
        String sql = "select * from activities where id = @Id";
        sql = sql.replace("@Id", id);
        return em.createNativeQuery(sql);
    }

    Query looped() {
        return em.createNativeQuery(loopA());
    }

    private String loopA() {
        return "select * from loop_a " + loopB();
    }

    private String loopB() {
        return " join loop_b on 1 = 1 " + loopA();
    }

    Query huge() {
        return em.createNativeQuery(Sql.longText());
    }
}
