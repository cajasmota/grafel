using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Http;
using MinimalApi;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapOrdersApiV1().RequireAuthorization();
app.MapPost("/logout", async (HttpContext c) => { await c.Response.WriteAsync("bye"); });
app.MapPut("/profile", Handlers.UpdateProfile);
app.MapDelete("/profile/{id:int}", Handlers.DeleteProfile);
app.MapPatch("/profile/{id:int}", Handlers.PatchProfile);
app.MapMethods("/check", ["GET"], Handlers.Check);
app.MapMethods("/report", [HttpMethods.Options], () => "ok");
app.MapPost("/named", handler: Handlers.Check);
app.MapGet(path: "/named-path", handler: Handlers.Check);
app.MapMethods("/named-verbs", verbs: ["GET"], handler: Handlers.Check);
app.MapHead("/health", Handlers.Check);
app.MapOptions("/health", Handlers.Check);

app.MapGrpcService<Greeting>();

var cache = new Cache();
cache.MapGet("/items", Handlers.Check);
