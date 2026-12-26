using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

[ApiController]
[Route("api/[controller]")]
public class OrdersController : ControllerBase {
    [HttpGet]
    public string List() => "orders";

    [HttpGet("{id:int}")]
    public string Get(int id) => "order";

    [HttpPost]
    public string Create(string name) => name;

    [HttpGet("[action]")]
    public string Ping() => "pong";

    [HttpGet("/health")]
    public string Health() => "ok";
}

[ApiController]
public class NoRouteController : ControllerBase {
    [HttpGet("orphan")]
    public string Orphan() => "no";
}
