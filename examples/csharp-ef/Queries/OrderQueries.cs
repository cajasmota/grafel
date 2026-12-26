using System.Collections.Generic;
using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class OrderQueries(ShopContext context) {
    public IEnumerable<Order> All() {
        return from o in context.Orders select o;
    }

    public Task<Order?> One(int id) {
        return context.Set<Order>().SingleOrDefaultAsync(o => o.Id == id);
    }

    public void UpdateStatuses() {
        context.Orders.Where(o => o.Status == "new").ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, "old"));
    }

    public void DeleteOld() {
        context.Orders.Where(o => o.Status == "old").ExecuteDeleteAsync();
    }

    public void AddToContext(Order order) {
        context.Add(order);
    }
}
