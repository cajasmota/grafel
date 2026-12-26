using System.Collections.Generic;
using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class OrderRepository {
    private readonly ShopContext _context;

    public OrderRepository(ShopContext context) { _context = context; }

    public async Task<Order> FindAsync(int id) {
        return await _context.Orders.FindAsync(id);
    }

    public async Task<List<Order>> ListAsync() {
        return await _context.Orders.Where(o => o.Id > 0).ToListAsync();
    }

    public Order Add(Order order) {
        return _context.Orders.Add(order).Entity;
    }

    public async Task AddAsync(Order order) {
        await _context.Orders.AddAsync(order);
    }

    public void Update(Order order) {
        _context.Orders.Update(order);
    }

    public void Remove(Order order) {
        _context.Orders.Remove(order);
    }

    public void Save() {
        _context.SaveChanges();
    }
}
