namespace Shapes;

public partial class Circle {
    public Circle Grow(int by) => new Circle(r + by);
}
