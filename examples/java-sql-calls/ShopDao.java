import java.sql.Connection;
import java.util.logging.Logger;

public class ShopDao {
    static final String FIND = "SELECT * FROM orders o JOIN items i ON i.order_id = o.id";
    static final String CLEAR = "DELETE FROM items WHERE order_id = ?";
    static final String sql = "SELECT * FROM default_orders";
    final String finalSql = "SELECT * FROM final_orders";
    String mutable = "SELECT * FROM mutable_tbl";

    ShopDao() {
        mutable = "SELECT * FROM mutable_other";
    }

    void find(Connection c) {
        c.prepareStatement(FIND);
    }

    void clear(Connection c) {
        c.prepareStatement(CLEAR);
    }

    void literalSelect(Connection c) {
        c.prepareStatement("SELECT * FROM invoices i JOIN payments p ON p.invoice_id = i.id");
    }

    void literalDelete(Connection c) {
        runQuery(c, "DELETE FROM sessions WHERE expired = 1");
    }

    void literalInsert(Connection c) {
        runQuery(c, "INSERT INTO audit_log (id, note) VALUES (?, ?)");
    }

    void literalUpdate(Connection c) {
        runQuery(c, "UPDATE accounts SET active = 0 WHERE id = ?");
    }

    void runQuery(Connection c, String sql) {
        c.prepareStatement(sql);
    }

    void variable(Connection c) {
        String query = "SELECT * FROM hidden_table";
        c.prepareStatement(query);
    }

    void concatenated(Connection c, String suffix) {
        c.prepareStatement("SELECT * FROM joined_table " + suffix);
    }

    void parameterShadow(Connection c, String sql) {
        c.prepareStatement(sql);
    }

    void localShadow(Connection c) {
        String sql = "SELECT * FROM actual_local";
        c.prepareStatement(sql);
    }

    void finalField(Connection c) {
        c.prepareStatement(finalSql);
    }

    void mutableField(Connection c) {
        c.prepareStatement(mutable);
    }

    void mutableThis(Connection c) {
        c.prepareStatement(this.mutable);
    }

    void helperSelect(Connection c) {
        runQuery(c, "SELECT * FROM audit_view");
    }

    void loggedLookalike(Logger log) {
        log.info("SELECT * FROM logged_table");
    }

    void prose(Connection c) {
        c.prepareStatement("orders shipped today");
        c.prepareStatement("Select the items from your cart");
        c.prepareStatement("delete from your inbox");
    }
}
