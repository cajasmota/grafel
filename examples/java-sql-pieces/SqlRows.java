import java.sql.Connection;

abstract class GenBase<T extends StoreRow> {
    private Connection con;

    void a(T row) {
        String sql = this.make(row);
        con.prepareStatement(sql);
    }

    String make(StoreRow r) {
        return "select * from " + r.storageName();
    }

    void replaced(T row) {
        String sql = "select * from old_rows";
        sql = this.make(row);
        con.prepareStatement(sql);
    }

    void noTable(T row) {
        String sql = this.label(row);
        con.prepareStatement(sql);
    }

    String label(StoreRow r) {
        return "row " + r.storageName();
    }

}

class GenSub extends GenBase<TeamRow> {
    void go(TeamRow row) {
        this.a(row);
    }

    void replacedByTeam(TeamRow row) {
        this.replaced(row);
    }

    void noTableTeam(TeamRow row) {
        this.noTable(row);
    }
}

class GenOther extends GenBase<OtherRow> {
    void goOther(OtherRow row) {
        this.a(row);
    }
}

class OtherRow extends StoreRow {
    public String storageName() {
        return "other_rows";
    }
}

class PlainRow {
    public String storageName() {
        return "plain_rows";
    }
}

class PlainDao {
    private Connection con;

    void w(PlainRow row) {
        String sql = String.format("insert into %s (id) values (?)", row.storageName());
        con.prepareStatement(sql).executeUpdate();
    }

    void newest(PlainRow row) {
        String sql = String.format("insert into %s (id) values (?)", row.storageName());
        sql = "insert into newest_rows (id) values (?)";
        con.prepareStatement(sql).executeUpdate();
    }
}

class HelperDao {
    private Connection con;

    void w(PlainRow row) {
        final String sql = this.make(row);
        con.prepareStatement(sql).executeUpdate();
    }

    String make(PlainRow r) {
        return "insert into " + r.storageName() + " (id) values (?)";
    }
}

class AbstractRowDao {
    private Connection con;

    void a(AbstractOrderRow row) {
        String sql = this.make(row);
        con.prepareStatement(sql);
    }

    String make(AbstractOrderRow r) {
        return "select * from " + r.storageName();
    }
}

class AbstractRowCaller {
    private AbstractRowDao dao;

    void load(OrderARow row) {
        dao.a(row);
    }
}

interface NamedRow {
    String storageName();
}

class NamedRowImpl implements NamedRow {
    public String storageName() {
        return "named_rows";
    }
}

class NamedRowDao {
    private Connection con;

    void a(NamedRow row) {
        String sql = this.make(row);
        con.prepareStatement(sql);
    }

    String make(NamedRow r) {
        return "select * from " + r.storageName();
    }
}

class NamedRowCaller {
    private NamedRowDao dao;

    void load(NamedRowImpl row) {
        dao.a(row);
    }
}

class NoSqlDao {
    private Connection con;

    void a(StoreRow row) {
        String sql = this.label(row);
        con.prepareStatement(sql);
    }

    String label(StoreRow r) {
        return "row " + r.storageName();
    }
}

class DirectConcreteDao {
    private Connection con;

    void q(ConcreteRow row) {
        String sql = "select * from " + row.rowName();
        con.prepareStatement(sql);
    }
}

class LiteralPrefixBaseDao {
    private Connection con;

    void q(AbstractRow row) {
        String sql = "select * from teams where x = " + row.rowName();
        con.prepareStatement(sql);
    }
}

class LocalOnlyDao {
    private Connection con;

    void plain() {
        String sql = "select * from local_rows";
        con.prepareStatement(sql);
    }
}
