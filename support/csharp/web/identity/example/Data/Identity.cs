using Microsoft.AspNetCore.Identity.EntityFrameworkCore;
using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class ApplicationUser {
    public string Id { get; set; } = "";
}

public class ApplicationDbContext : IdentityDbContext<ApplicationUser> {
    protected override void OnModelCreating(ModelBuilder builder) {
        base.OnModelCreating(builder);
        builder.Entity<ApplicationUser>().ToTable("Users");
    }
}

public class AdminDbContext : IdentityDbContext {
}

public class Product {
    public int Id { get; set; }
}

public class ShopDbContext : DbContext {
    public DbSet<Product> Products { get; set; }
}

public class Customer {
}

public class CustomerDbContext : IdentityDbContext<Customer> {
}

public class DerivedDbContext : ApplicationDbContext {
}
