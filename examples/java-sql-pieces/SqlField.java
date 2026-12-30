import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;
import java.sql.Statement;

public class SqlField {
    static final String FIND = "SELECT * FROM orders o WHERE " + SqlFragments.active("o.status");
    static final String FIND_JOIN = SqlFragments.fromOrders() + SqlFragments.joinItems();
    static final String FIND_CONST = SqlFragments.fromOrders() + SqlFragments.whereKnown();
    static final String FIND_UNKNOWN = "SELECT * FROM orders o WHERE " + SqlFragments.unknown();
    static final String FIND_CYCLE = "SELECT * FROM cycle_orders c WHERE " + SqlFragments.cycleA();
    static final String MESSAGE = "hello " + SqlFragments.nonSql();
    static final String CYC_A = "SELECT * FROM cyc_a WHERE x = 1 " + CYC_B;
    static final String CYC_B = "SELECT * FROM cyc_b WHERE x = 2 " + CYC_A;
    static final String CYC_OUTER = "SELECT * FROM cycle_outer WHERE " + CYC_A;
    static final String DEEP = "SELECT * FROM deep_base WHERE " + SqlFragments.d1();
    private EntityManager em;

    void load() {
        em.createNativeQuery(FIND);
    }

    void loadJoin() {
        em.createNativeQuery(FIND_JOIN);
    }

    void loadConst() {
        em.createNativeQuery(FIND_CONST);
    }

    void loadUnknown() {
        em.createNativeQuery(FIND_UNKNOWN);
    }

    void loadCycle() {
        em.createNativeQuery(FIND_CYCLE);
    }

    void loadMessage() {
        em.createNativeQuery(MESSAGE);
    }

    void loadCyclic() {
        em.createNativeQuery(CYC_A);
    }

    void loadCycleOuter() {
        em.createNativeQuery(CYC_OUTER);
    }

    void loadDeep() {
        em.createNativeQuery(DEEP);
    }

    void raw(Statement st) {
        st.executeQuery(FIND);
    }
}
