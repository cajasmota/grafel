package a.b;

import java.util.*;
import java.util.function.Function;
import static a.b.Util.twice;

interface Shape { double area(); default String label() { return name() + area(); } String name(); }
abstract class Base<T extends Shape> { protected T item; T get() { return item; } void set(T t) { this.item = t; } }
class Circle implements Shape { double r; public double area() { return twice(r); } public String name() { return "circle"; } Circle grow(int by) { return this; } Circle grow(String by) { return this; } }
class Holder extends Base<Circle> {
    Map<String, List<Circle>> byName = new HashMap<>();
    enum Mode { FAST, SLOW; Mode flip() { return this; } }
    record Pair(Circle left, Circle right) { Circle first() { return left(); } }
    double run(List<Circle> all, Optional<Circle> maybe) {
        get().grow(1).grow("x").area();
        for (Circle c : all) { c.name(); }
        for (var e : byName.entrySet()) { e.getValue().get(0).label(); }
        all.stream().filter(c -> c.area() > 1).map(c -> c.grow(2)).forEach(x -> x.name());
        all.stream().map(Circle::name).findFirst();
        maybe.map(m -> m.grow(3)).ifPresent(m -> m.area());
        Mode.valueOf("FAST").flip();
        new Pair(get(), get()).first().area();
        Shape anon = new Shape() { public double area() { return helper(); } public String name() { return "anon"; } double helper() { return 1; } };
        anon.area();
        { Shape get = anon; get.name(); }
        unknown().area();
        return super.get().area();
    }
}
