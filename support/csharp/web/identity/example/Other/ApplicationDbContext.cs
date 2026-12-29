using Microsoft.EntityFrameworkCore;

namespace Other;

public class Order {
    public int Id { get; set; }
}

public class ApplicationDbContext : DbContext {
    public DbSet<Order> Orders { get; set; }
}
