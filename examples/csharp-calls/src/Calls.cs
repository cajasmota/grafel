using Shop.Models;

namespace Shop.Calls;

public enum Kind { First, Second }

public class Caller {
    public void Build(decimal deductible = 0m) { }
    public void Payer(int id, string name, params Kind[] types) { }
    public int Pick(int a = 1, int b = 2) => a;
    public int Pick(int a = 1) => a;
    public void Run() {
        this.Build();                                              // CALLS Caller.Build
        this.Build(deductible: 10m);                               // CALLS Caller.Build
        this.Payer(1, "x", Kind.First, Kind.Second);               // CALLS Caller.Payer
        var p = OrderService.Pending();                            // CALLS OrderService.Pending
        var q = OrderService.Pending(n: 2);                        // CALLS OrderService.Pending
        this.Pick();                                               // CALLS Caller.Pick (one parameter left out)
    }
}

public static class OrderService {
    public static Order Pending(int n = 1, string? note = null) => new Order();
}
