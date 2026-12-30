using Microsoft.EntityFrameworkCore;

public class ShadowOrder {
    public int Id { get; set; }
    public string Status { get; set; } = "new";
}

public class ShadowContext : DbContext {
    public DbSet<ShadowOrder> ShadowOrders { get; set; }

    protected override void OnModelCreating(ModelBuilder modelBuilder) {
        modelBuilder.Entity<ShadowOrder>().ToTable("probe_table");
    }
}

public class ShadowQueries(ShadowContext context) {
    public void SaveAll() {
        context.ShadowOrders.Where(o => o.Status == "new").ExecuteUpdateAsync(s => s.SetProperty(o => o.Status, "old"));
    }

    (
}
