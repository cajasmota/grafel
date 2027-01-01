using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Routing;

namespace Web;

public static class GuardedGroup {
    public static RouteGroupBuilder MapGuarded(this IEndpointRouteBuilder app) {
        var api = app.MapGroup("/guarded");
        api.MapGet("/check", Handlers.Ping);
        return api;
    }

    public static void MapSeparate(this IEndpointRouteBuilder app) {
        var api = app.MapGroup("/sep-other");
        api.MapGet("/two", Handlers.Ping);
    }
}
