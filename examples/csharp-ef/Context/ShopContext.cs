using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class ShopContext : DbContext {
    public DbSet<Order> Orders { get; set; }
    public DbSet<Customer> Customers { get; set; }
    public DbSet<CatalogItem> CatalogItems { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder) {
        modelBuilder.Entity<Order>().ToTable("orders");
    }
}

class PaymentMethodConfiguration : IEntityTypeConfiguration<PaymentMethod> {
    public void Configure(EntityTypeBuilder<PaymentMethod> builder) {
        builder.ToTable("paymentmethods");
    }
}

public class NotAContext {
    public DbSet<Shadow> Shadows { get; set; }
}
