public class RowDaoService {
    private ShopOrderDao orderDao;
    private SpecialOrderDao specialDao;
    private BaseDao<ShopItemRow> itemDao;
    private DynamicDao dynamicDao;
    private SimpleDao simpleDao;
    private BaseDao<SpecialRow> specialRowDao;

    public void save(ShopOrderRow row) {
        orderDao.insert(row);
    }

    public void load(long id) {
        orderDao.findById(id);
    }

    public void retrieve(ShopOrderRow row) {
        orderDao.retrieve(row);
    }

    public void change(ShopOrderRow row) {
        orderDao.update(row);
    }

    public void remove(ShopOrderRow row) {
        orderDao.delete(row);
    }

    public void saveSpecial(ShopOrderRow row) {
        specialDao.insert(row);
    }

    public void saveItem(ShopItemRow row) {
        itemDao.insert(row);
    }

    public void loadItem(long id) {
        itemDao.findById(id);
    }

    public void saveDynamic(DynamicRow row) {
        dynamicDao.insert(row);
    }

    public void saveSimple(ShopOrderRow row) {
        simpleDao.insert(row);
    }

    public void loadSimple(long id) {
        simpleDao.findById(id);
    }

    public void saveSpecialRow(SpecialRow row) {
        specialRowDao.insert(row);
    }

    public String label(TableLabel label) {
        return label.getTableName();
    }
}
