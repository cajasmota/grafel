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

class TableLabel {
    public String getTableName() {
        return "label_table";
    }
}
