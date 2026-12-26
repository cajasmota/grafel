using Microsoft.AspNetCore.Builder;
using Web;

var builder = WebApplication.CreateBuilder(args);
var app = builder.Build();

app.MapGet("/ping", Handlers.Ping);
app.MapPost("/ping", () => "ok");
var g = app.MapGroup("/api");
g.MapGet("/grouped", Handlers.Ping);
