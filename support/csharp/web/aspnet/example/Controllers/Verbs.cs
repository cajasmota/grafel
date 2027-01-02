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

[Route("api/[controller]")]
public class ShopController : Controller {
    [HttpPost("~/root")]
    public IActionResult Root() => null;

    [AcceptVerbs("PUT", "PATCH", Route = "acc")]
    public IActionResult Accept() => null;

    [HttpGet("/abs")]
    public IActionResult Absolute() => null;

    [HttpPost]
    [Route("/abs")]
    public IActionResult AbsoluteRoute() => null;

    [Route("~/x")]
    [HttpGet]
    public IActionResult RootRoute() => null;

    [AcceptVerbs("GET")]
    [Route("y")]
    public IActionResult AcceptWithRoute() => null;

    [HttpGet("a~/b")]
    public IActionResult InnerTilde() => null;

    [HttpPut("~/separate")]
    [HttpPatch("relative")]
    public IActionResult SeparateTemplates() => null;

    [Route("/any")]
    public IActionResult AbsoluteAny() => null;
}

[Area("admin")]
[Route("[area]/[controller]")]
public class AreaShopController : Controller {
    [HttpGet]
    public IActionResult Index() => null;
}

[Route("[area]/[controller]")]
public class MissingAreaController : Controller {
    [HttpGet]
    public IActionResult Index() => null;
}

public class SoloController : Controller {
    [HttpPost("~/solo-post")]
    public IActionResult Post() => null;

    [AcceptVerbs("PUT", Route = "solo")]
    public IActionResult Put() => null;

    [Route("/solo-any")]
    public IActionResult Any() => null;
}

[Route("first")]
[Route("second")]
public class MultipleRoutesController : Controller {
    [HttpGet]
    [Route("one")]
    [Route("~/two")]
    public IActionResult Get() => null;

    [AcceptVerbs("get", "pAtCh")]
    public IActionResult MixedCase() => null;

    [HttpGet(Routes.List)]
    public IActionResult Constant() => null;

    private static class Routes {
        public const string List = "list";
    }
}
