public class ShopOrderRow {
    public static final String TABLE_NAME = "shop_orders";

    public String getTableName() {
        return TABLE_NAME;
    }
}

class SpecialRow extends ShopOrderRow {
    public static final String TABLE = "special_orders";
}

class ShopItemRow {
    public String getTableName() {
        return "shop_items";
    }
}

class DynamicRow {
    private String table;

    public String getTableName() {
        return table;
    }
}

class StorageRow {
    public String storageName() {
        return "storage_items";
    }
}

class TableLabel {
    public String getTableName() {
        return "label_table";
    }
}

abstract class AbstractRow {
    public String rowName() {
        return "abstract_table";
    }
}

class ChildRow extends AbstractRow {
    public String rowName() {
        return "child_table";
    }
}

class ConcreteRow {
    public String rowName() {
        return "base_table";
    }
}

class OverrideRow extends ConcreteRow {
    public String rowName() {
        return "override_table";
    }
}
