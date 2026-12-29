using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class VerbsController : Controller {
    [HttpHead]
    public IActionResult Head() => null;

    [HttpOptions]
    public IActionResult Options() => null;

    [AcceptVerbs("GET", "POST")]
    public IActionResult Accept() => null;

    [HttpGet]
    [HttpPost("custom")]
    public IActionResult Mix() => null;

    [HttpGet("")]
    public IActionResult Empty() => null;

    [AcceptVerbs("GET", Route = "custom")]
    public IActionResult WithRoute() => null;
}
