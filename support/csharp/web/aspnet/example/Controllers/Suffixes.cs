using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class AttrController : Controller {
    [HttpGetAttribute]
    public IActionResult Get() => null;

    [NonActionAttribute]
    public IActionResult Na() => null;

    [HttpGet]
    [RouteAttribute("routed")]
    public IActionResult Routed() => null;
}

[RouteAttribute("api/[controller]")]
public class AttrRouteController : ControllerBase {
    [HttpGetAttribute]
    public IActionResult Get() => null;
}
