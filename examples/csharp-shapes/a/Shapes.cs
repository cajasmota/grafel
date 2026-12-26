global using System.Text;
using System;
using System.Collections.Generic;
using static Shapes.Util;
using Alias = Shapes.Util;
using ListAlias = System.Collections.Generic.List<int>;

namespace Shapes;

public interface IShape { double Area(); }
public enum Mode { Fast, Slow }
public delegate void Notify(string name);
public struct Point {
    public int X;
    public int Y;
    public double Len() => X + Y;
}
public record Pair(Circle Left, Circle Right);
public static class Util {
    public static double Twice(double d) => d * 2;
}
[Obsolete("old")]
public abstract class Base {
    protected int item;
    public Base(int item) { this.item = item; }
    public int Item { get { return item; } }
}
public partial class Circle : Base, IShape {
    private double r;
    public Circle(double r) : base(0) { this.r = r; item = 1; }
    public double Area() { return Util.Twice(r); }
    public static Circle operator +(Circle a, Circle b) { return new Circle(a.r + b.r); }
    public int Size { get { return this.item; } }
    public void Run() {
        int local = (int)Area();
        Circle c = new Circle(r);
        var n = local + c.Size;
        int Helper(int x) { return x + n; }
        Helper(local);
    }
}
class Holder : Base, IShape {
    Pair p = new Pair(new Circle(1), new Circle(2));
    public Holder() : base(3) {}
    public double Area() => p.Left.Area();
}
