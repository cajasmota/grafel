using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Routing;

namespace MinimalApi;

public static class OrdersApi
{
    public static RouteGroupBuilder MapOrdersApiV1(this IEndpointRouteBuilder app)
    {
        var api = app.MapGroup("api/orders").HasApiVersion(1.0);
        var v1 = app.MapGroup("/api/items").HasApiVersion(1.0);
        var v2 = app.MapGroup("/api/items").HasApiVersion(2.0);

        api.MapGet("{orderId:int}", GetOrderAsync)
            .WithName("GetOrder")
            .RequireAuthorization();
        api.MapPost("/", CreateOrderAsync);
        api.MapGet("orders/{orderId:minlength(1)}", GetOrderAsync);
        v1.MapGet("/all", ListV1);
        v2.MapGet("/all", ListV2);
        return api;
    }

    public static Task<Order> GetOrderAsync(int orderId) => Task.FromResult(new Order());
    public static Task<Order> CreateOrderAsync(CreateOrder request) => Task.FromResult(new Order());
    public static Task<List<Order>> ListV1() => Task.FromResult(new List<Order>());
    public static Task<List<Order>> ListV2() => Task.FromResult(new List<Order>());
}

public class Order { }
public class CreateOrder { }

public static class Handlers
{
    public static void UpdateProfile() { }
    public static void DeleteProfile(int id) { }
    public static void PatchProfile(int id) { }
    public static string Check() => "ok";
}

public class Cache
{
    public void MapGet(string path, System.Action handler) { }
}

public class Greeting { }
