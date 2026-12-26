using Shop.Models;

namespace Shop.Util;

public static class Util {
    public static double Twice(double d) => d * 2;
    public static Order Wrap(this Order o) => o;
}
