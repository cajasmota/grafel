using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Routing;

namespace Web;

public class NotGroup {
    public string MapThings() => "no";
}

public class OtherGroupFactory {
    public RouteGroupBuilder MapThings(IEndpointRouteBuilder app) {
        var other = app.MapGroup("/other");
        other.MapGet("/leak", Handlers.Ping);
        return other;
    }
}
