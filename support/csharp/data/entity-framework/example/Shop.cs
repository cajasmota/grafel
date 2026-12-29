using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class ClientRequest {
    public Guid Id { get; set; }
}

public class Order {
    public int Id { get; set; }
    public ICollection<OrderItem> OrderItems { get; set; }
}

public class OrderItem {
    public int Id { get; set; }
}

public class UnknownEntity {
    public int Id { get; set; }
}

public class ShopContext : DbContext {
    public DbSet<ClientRequest> Requests { get; set; }
    public DbSet<Order> Orders { get; set; }
    public DbSet<OrderItem> OrderItems { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder) {
        modelBuilder.Entity<ClientRequest>().ToTable("requests");
        modelBuilder.Entity<Order>().ToTable("orders");
        modelBuilder.Entity<OrderItem>().ToTable("orderItems");
    }
}

public class RequestManager {
    private readonly ShopContext _context;

    public RequestManager(ShopContext context) { _context = context; }

    public async Task<bool> ExistAsync(Guid id) {
        var request = await _context.FindAsync<ClientRequest>(id);
        return request != null;
    }

    public async Task CreateRequestForCommandAsync<T>(Guid id) {
        var exists = await ExistAsync(id);
        var request = exists ?
            throw new InvalidOperationException("exists") :
            new ClientRequest()
            {
                Id = id,
            };
        _context.Add(request);
        await _context.SaveChangesAsync();
    }

    public async Task<bool> UnknownFind(Guid id) {
        var missing = await _context.FindAsync<UnknownEntity>(id);
        return missing != null;
    }

    public void AddUnknown(object value) {
        _context.Add(value);
    }
}

public class OrderRepository {
    private readonly ShopContext _context;

    public OrderRepository(ShopContext context) { _context = context; }

    public async Task<Order> GetAsync(Order order) {
        await _context.Entry(order).Collection(i => i.OrderItems).LoadAsync();
        return order;
    }

    public void Update(Order order) {
        _context.Entry(order).State = EntityState.Modified;
    }

    public void MarkUnchanged(Order order) {
        _context.Entry(order).State = EntityState.Unchanged;
    }

    public void Detach(Order order) {
        _context.Entry(order).State = EntityState.Detached;
    }

    public void UpdateUnknown(UnknownEntity unknown) {
        _context.Entry(unknown).State = EntityState.Modified;
    }

    public void PlainAssignment(Order order) {
        order.Id = 4;
    }
}

public class FakeEntry {
    public FakeEntry State { get; set; }
    public FakeCollection Collection(Func<Order, ICollection<OrderItem>> pick) { return new FakeCollection(); }
}

public class FakeCollection {
    public Task LoadAsync() { return Task.CompletedTask; }
}

public class PlainContext {
    public Task<T> FindAsync<T>(Guid id) { return Task.FromResult<T>(default); }
    public void Add(object item) { }
    public FakeEntry Entry(object entity) { return new FakeEntry(); }
}

public static class PlainUse {
    public static async Task Find(PlainContext context) {
        await context.FindAsync<Order>(Guid.NewGuid());
    }

    public static void Add(PlainContext context, Order order) {
        context.Add(order);
    }

    public static async Task Load(PlainContext context, Order order) {
        await context.Entry(order).Collection(i => i.OrderItems).LoadAsync();
    }

    public static void Update(PlainContext context, Order order) {
        context.Entry(order).State = EntityState.Modified;
    }
    public static void AddBad(ShopContext c, bool flag) {
        var a = flag ? (object)new ClientRequest() : null; c.Add(a);
        var b = flag ? new ClientRequest() as object : null; c.Add(b);
        var d = flag ? new ClientRequest[1] : null; c.Add(d);
    }
}
