using System.Threading.Tasks;
using Microsoft.EntityFrameworkCore;

namespace Shop.Data;

public class CatalogServices(ShopContext context) {
    public ShopContext Context { get; } = context;
}

public static class CatalogApi {
    public static async Task<CatalogItem?> Get(CatalogServices services, int id) {
        return await services.Context.CatalogItems.SingleOrDefaultAsync(i => i.Id == id);
    }

    public static void Add(CatalogServices services, CatalogItem item) {
        services.Context.CatalogItems.Add(item);
    }

    public static async Task<Customer?> Find(ShopContext context, int id) {
        return await context.Customers.FindAsync(id);
    }
}
