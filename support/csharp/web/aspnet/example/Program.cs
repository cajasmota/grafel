using Microsoft.AspNetCore.Builder;
using Web;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddScoped<HookStore>();
builder.Services.AddSingleton<RegisteredService>();
builder.Services.AddDbContext<CatalogDb>();
var app = builder.Build();
app.MapContracts();

app.MapGet("/ping", Handlers.Ping);
app.MapPost("/ping", () => "ok");
var g = app.MapGroup("/api");
g.MapGet("/grouped", Handlers.Ping);
var secured = app.MapGroup("/secured").RequireAuthorization();
secured.MapGet("/ping", Handlers.Ping);
app.MapPost("/policy", () => "ok").RequireAuthorization("P");
app.MapGuarded().RequireAuthorization("GroupPolicy");
app.MapSeparate();
var sep = app.MapGroup("/sep");
sep.RequireAuthorization("S");
sep.MapGet("/one", Handlers.Ping);
new NotGroup().MapThings().RequireAuthorization("P");
app.MapPost("/logout", async (HttpContext c) => { await c.Response.WriteAsync("bye"); });
app.MapGet("/logout", () => "again");
g.MapPost("/logout", (HttpContext c) => { c.Response.StatusCode = 200; });
var routes = new Routes();
routes.MapPost("/ghost", () => "no");
app.MapPost("/null", null);
app.MapPost("/ternary", args.Length > 0 ? "A" : "B");
var stored = () => "stored";
app.MapGet("/stored", stored);
var storedBlock = (HttpContext c) => { c.Response.StatusCode = 204; };
app.MapPost("/stored-block", storedBlock);
var notLambda = args.Length > 0 ? "A" : "B";
app.MapPost("/stored-ternary", notLambda);
var fb = new SomeFactory().Build();
fb.MapPost("/ghost2", () => "no");

class SomeFactory {
    public Routes Build() => new Routes();
}

public class GroupHolder {
    static WebApplication app2 = WebApplication.CreateBuilder().Build();
    static RouteGroupBuilder grp = app2.MapGroup("/f");
    public static void Register() {
        grp.MapPost("/x", () => "field");
    }
}
