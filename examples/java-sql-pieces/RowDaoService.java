public class RowDaoService {
    private ShopOrderDao orderDao;
    private SpecialOrderDao specialDao;
    private BaseDao<ShopItemRow> itemDao;
    private DynamicDao dynamicDao;
    private SimpleDao simpleDao;
    private BaseDao<SpecialRow> specialRowDao;
    private StorageItemDao storageDao;
    private NamedDao<AbstractRow> abstractDao;
    private NamedDao<ConcreteRow> concreteDao;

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

    public void saveStorage(StorageRow row) {
        storageDao.store(row);
    }

    public void loadStorage(StorageRow row) {
        storageDao.fetch(row);
    }

    public void saveOther(ShopOrderRow row) {
        orderDao.insertOther(row);
    }

    public void logOrder(ShopOrderRow row) {
        orderDao.log(row);
    }

    public void saveThenSelect(ShopOrderRow row) {
        orderDao.insertThenSelect(row);
    }

    public void saveAbstract(AbstractRow row) {
        abstractDao.insert(row);
    }

    public void saveConcrete(ConcreteRow row) {
        concreteDao.insert(row);
    }

    public String label(TableLabel label) {
        return label.getTableName();
    }
}
