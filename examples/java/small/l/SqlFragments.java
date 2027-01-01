public class SqlFragments {
    static final String WHERE_ACTIVE = "o.active = 1";

    static String active(String column) {
        return column + " = 1";
    }

    static String fromOrders() {
        return "SELECT * FROM orders o";
    }

    static String joinItems() {
        return " join items i on i.order_id = o.id";
    }

    static String whereKnown() {
        return " WHERE " + WHERE_ACTIVE;
    }

    static native String unknown();

    static String cycleA() {
        return " join cycle_a a on 1 = 1 " + cycleB();
    }

    static String cycleB() {
        return " join cycle_b b on 1 = 1 " + cycleA();
    }

    static String nonSql() {
        return "not a query";
    }

    static String d1() {
        return " AND c1 = 1 " + d2();
    }

    static String d2() {
        return " AND c2 = 2 " + d3();
    }

    static String d3() {
        return " AND c3 = 3 " + d4();
    }

    static String d4() {
        return " AND c4 = 4 " + d5();
    }

    static String d5() {
        return " AND c5 = 5 " + d6();
    }

    static String d6() {
        return " AND c6 = 6 " + d7();
    }

    static String d7() {
        return " AND c7 IN (SELECT id FROM deep_edge) " + d8();
    }

    static String d8() {
        return " AND c8 IN (SELECT id FROM deep_hidden)";
    }
}
