import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;
import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.Statement;
import java.text.MessageFormat;
import java.util.Set;

abstract class BaseStore<T extends StoreRow> {
    private Connection con;
    private EntityManager em;
    private org.slf4j.Logger log;
    protected Class<T> type;

    public void insert(StoreRow row) {
        Set<String> columns = this.columns(row.storageName());
        final String text = this.buildInsert(row.storageName(), columns);
        this.log.debug(text);
        try (PreparedStatement st = con.prepareStatement(text, 1)) {
            st.executeUpdate();
        }
    }

    public void update(StoreRow row) {
        String text = this.buildUpdate(row.storageName());
        con.prepareStatement(text);
    }

    public void delete(StoreRow row) {
        String text = this.buildDelete(row.storageName());
        Statement st = null;
        st.executeUpdate(text);
    }

    public void select(StoreRow row) {
        String text = this.buildQuery(row.storageName());
        em.createNativeQuery(text).getResultList();
    }

    public void count(StoreRow row) {
        String text = this.buildCount(row.storageName());
        em.createNativeQuery(text).getResultList();
    }

    public void pick(StoreRow row) {
        String text = this.buildPick(row.storageName());
        em.createNativeQuery(text).getResultList();
    }

    public void save(StoreRow r) {
        this.insert(r);
    }

    public void createNew() {
        this.insert(type.newInstance());
    }

    public void logOnly(StoreRow row) {
        String text = this.buildQuery(row.storageName());
        this.log.debug(text);
    }

    public void loop(StoreRow row) {
        String text = this.buildLoop(row.storageName());
        em.createNativeQuery(text).getResultList();
    }

    protected Set<String> columns(String name) {
        return null;
    }

    protected String buildInsert(String table, Set<String> c) {
        StringBuilder b = new StringBuilder("INSERT INTO ");
        StringBuilder v = new StringBuilder(") VALUES (");
        b.append(table);
        b.append(" (");
        for (String col : c) {
            b.append(col);
            b.append(",");
        }
        b.append(v);
        return b.toString();
    }

    protected String buildUpdate(String table) {
        StringBuilder b = new StringBuilder();
        b.append("UPDATE ")
            .append(table)
            .append(" SET name = ?");
        return b.toString();
    }

    protected String buildDelete(String table) {
        return String.format("DELETE FROM %s WHERE id = ?", table);
    }

    protected String buildQuery(String table) {
        StringBuilder b = new StringBuilder();
        b.append("SELECT * FROM ").append(table);
        return b.toString();
    }

    protected String buildCount(String table) {
        return MessageFormat.format("SELECT COUNT(*) FROM {0}", table);
    }

    protected String buildPick(String table) {
        if (table != null) {
            return "SELECT a FROM " + table;
        }
        return "UPDATE " + table + " SET a = 1";
    }

    protected String buildLoop(String table) {
        StringBuilder b = new StringBuilder();
        for (int i = 0; i < 2; i++) {
            b.append("x");
        }
        b.append("SELECT * FROM ").append(table);
        return b.toString();
    }
}

class StoreRow {
    public String storageName() {
        return "store_rows";
    }
}

class TeamRow extends StoreRow {
    public static final String TABLE = "teams";

    public String storageName() {
        return TABLE;
    }
}

abstract class AbstractOrderRow {
    public String storageName() {
        return "order_rows";
    }

    public abstract String kind();
}

class OrderARow extends AbstractOrderRow {
    public String storageName() {
        return "orders_a";
    }

    public String kind() {
        return "a";
    }
}

class OrderBRow extends AbstractOrderRow {
    public String storageName() {
        return "orders_b";
    }

    public String kind() {
        return "b";
    }
}

class TeamStore extends BaseStore<TeamRow> {
    void directLocal() {
        String q = buildQuery("squads");
        em.createNativeQuery(q);
    }

    void directLiteral() {
        em.createNativeQuery(buildQuery("squads2"));
    }

    void createTeam(TeamRow team) {
        this.insert(team);
    }

    void updateTeam(TeamRow team) {
        this.update(team);
    }

    void deleteTeam(TeamRow team) {
        this.delete(team);
    }

    void findTeam(TeamRow team) {
        this.select(team);
    }

    void countTeam(TeamRow team) {
        this.count(team);
    }

    void pickTeam(TeamRow team) {
        this.pick(team);
    }

    void saveTeam(TeamRow team) {
        this.save(team);
    }

    void createTeamNew() {
        this.insert(type.newInstance());
    }

    void logTeam(TeamRow team) {
        this.logOnly(team);
    }

    void loopTeam(TeamRow team) {
        this.loop(team);
    }
}

class AbstractStore extends BaseStore<AbstractOrderRow> {
    void saveAbstract(AbstractOrderRow row) {
        this.insert(row);
    }
}

class LoopBase<T extends StoreRow> {
    private EntityManager em;

    public void run(T row) {
        for (int i = 0; i < 2; i++) {
            String text = this.buildQuery(row.storageName());
            em.createNativeQuery(text).getResultList();
        }
    }

    protected String buildQuery(String table) {
        StringBuilder b = new StringBuilder();
        b.append("SELECT * FROM ").append(table);
        return b.toString();
    }
}

class LoopTeamStore extends LoopBase<TeamRow> {
    void read(TeamRow row) {
        this.run(row);
    }
}

class QuietBase<T extends StoreRow> {
    private EntityManager em;

    public void logVia(T row) {
        String text = this.buildQuery(row.storageName());
        this.executeLog(text);
    }

    protected String buildQuery(String table) {
        return "SELECT * FROM " + table;
    }

    void executeLog(String text) {
        System.out.println(text);
    }
}

class QuietTeamStore extends QuietBase<TeamRow> {
    void quiet(TeamRow row) {
        this.logVia(row);
    }
}

class WhereBase<T extends StoreRow> {
    private EntityManager em;

    public void filtered(StoreRow row) {
        String text = this.buildWhere(row.storageName());
        em.createNativeQuery(text).getResultList();
    }

    protected String buildWhere(String table) {
        StringBuilder b = new StringBuilder();
        b.append("SELECT * FROM ").append(table);
        for (int i = 0; i < 2; i++) {
            b.append(" WHERE ");
            b.append(i);
        }
        return b.toString();
    }
}

class WhereTeamStore extends WhereBase<TeamRow> {
    void find(TeamRow row) {
        this.filtered(row);
    }
}

class PrefixBase<T extends StoreRow> {
    private EntityManager em;

    public void prefixed(StoreRow row) {
        String text = this.buildLog(row.toString());
        em.createNativeQuery(text).getResultList();
    }

    protected String buildLog(String suffix) {
        return "SELECT * FROM log_" + suffix;
    }
}

class PrefixTeamStore extends PrefixBase<TeamRow> {
    void prefix(TeamRow row) {
        this.prefixed(row);
    }
}

class DirectPrefixDao {
    private EntityManager em;

    public void find(String year) {
        em.createNativeQuery("SELECT * FROM log_" + year).getResultList();
    }
}
