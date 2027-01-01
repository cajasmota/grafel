using System.Threading.Tasks;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Http.HttpResults;

namespace Web;

public static class ContractEndpoints {
    public static void MapContracts(this IEndpointRouteBuilder api) {
        api.MapGet("/cost-reports", (Shop.Infrastructure.CostReports reports) => reports.Year());
        api.MapPost("/cost-reports", (Shop.Infrastructure.CostReports reports) => reports.Year());
        api.MapPost("/contracts/items", CreateItem);
        api.MapPost("/contracts/result", GetResult);
        api.MapPost("/contracts/lambda", (CreateOrderRequest request) => new OrderDto());
        api.MapGet("/types", async (ShopContext context) => "types");
        api.MapPost("/hook", (HookData data, HookStore store) => "ok");
        api.MapPost("/registered", (RegisteredService service) => "ok");
        api.MapPost("/db", (CatalogDb db) => "ok");
        api.MapPost("/two", (HookData first, UpdateOrderRequest second) => "ok");
    }

    public static async Task<Created> CreateItem([AsParameters] CatalogServices services, CatalogItem product) => null;

    public static async Task<Results<Ok<CatalogItem>, NotFound>> GetResult([AsParameters] CatalogServices services) => null;
}
