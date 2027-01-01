import jakarta.persistence.EntityManager;
import jakarta.persistence.Query;

public class BaseDao<T> {
    private EntityManager em;
    private Query fieldQuery;

    public void insert(T row) {
        em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)").executeUpdate();
    }

    public T findById(long id) {
        return null;
    }

    public void retrieve(T row) {
        em.createNativeQuery("select * from " + row.getTableName()).getResultList();
    }

    public void update(T row) {
        em.createNativeQuery("update " + row.getTableName() + " set name = ?").executeUpdate();
    }

    public void delete(T row) {
        em.createNativeQuery("delete from " + row.getTableName()).executeUpdate();
    }

    public void insertOther(T row) {
        String other = "select * from secret_table";
        em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)").executeUpdate();
    }

    public void log(T row) {
        System.out.println("select * from " + row.getTableName());
    }

    public String insertThenSelect(T row) {
        em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)").executeUpdate();
        return "select * from secret_table";
    }

    public int insertReturning(T row) {
        return em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)").executeUpdate();
    }

    public void insertLocal(T row) {
        int n = em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)").executeUpdate();
    }

    public void insertQueryVar(T row) {
        Query q = em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)");
        q.executeUpdate();
    }

    public void insertAssigned(T row) {
        Query q;
        q = em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)");
        q.executeUpdate();
    }

    public void insertField(T row) {
        this.fieldQuery = em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)");
        this.fieldQuery.executeUpdate();
    }

    public void insertTry(T row) {
        try (Query q = em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)")) {
            q.executeUpdate();
        }
    }

    public void insertLambda(T row) {
        Runnable r = () -> em.createNativeQuery("insert into " + row.getTableName() + " (id) values (?)").executeUpdate();
        r.run();
    }

    public String returnText(T row) {
        return "select * from " + row.getTableName();
    }
}

class SimpleDao {
    private EntityManager em;

    public void insert(ShopOrderRow row) {
        em.createNativeQuery("insert into " + row.TABLE_NAME + " (id) values (?)").executeUpdate();
    }

    public ShopOrderRow findById(long id) {
        return null;
    }
}

class StorageDao<T> {
    private EntityManager em;

    public void store(T row) {
        em.createNativeQuery("insert into " + row.storageName() + " (id) values (?)").executeUpdate();
    }

    public void fetch(T row) {
        em.createNativeQuery("select * from " + row.storageName()).getResultList();
    }

    public int storeReturning(T row) {
        return em.createNativeQuery("insert into " + row.storageName() + " (id) values (?)").executeUpdate();
    }
}

class ShopOrderDao extends BaseDao<ShopOrderRow> {
}

class SpecialOrderDao extends ShopOrderDao {
}

class ShopItemDao extends BaseDao<ShopItemRow> {
}

class DynamicDao extends BaseDao<DynamicRow> {
}

class StorageItemDao extends StorageDao<StorageRow> {
}

class NamedDao<T> {
    private EntityManager em;

    public void insert(T row) {
        em.createNativeQuery("insert into " + row.rowName() + " (id) values (?)").executeUpdate();
    }
}
