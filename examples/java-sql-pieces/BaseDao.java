public class BaseDao<T> {
    public void insert(T row) {
    }

    public T findById(long id) {
        return null;
    }

    public void retrieve(T row) {
    }

    public void update(T row) {
    }

    public void delete(T row) {
    }
}

class SimpleDao {
    public void insert(ShopOrderRow row) {
    }

    public ShopOrderRow findById(long id) {
        return null;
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
