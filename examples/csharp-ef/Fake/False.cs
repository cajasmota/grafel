using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class FakeModel {
    public object Entity<T>() { return null; }
    public object Set<T>() { return null; }
}

public class GenericQueries<TContext> where TContext : DbContext {
    private readonly TContext _context;

    public GenericQueries(TContext context) { _context = context; }

    public object Orders() {
        return _context.Set<Order>();
    }
}

public static class FakeUse {
    public static void Map(FakeModel c) {
        c.Entity<Customer>().ToTable("oops_customers");
        var b = c.Entity<PaymentMethod>();
        b.ToTable("oops_payments");
    }

    public static void Read(FakeModel c) {
        var items = c.Set<Order>();
    }
}
