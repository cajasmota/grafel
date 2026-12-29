using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

[Route("api/[controller]")]
public class RouteBaseController : ControllerBase {
}

public class DerivedRouteController : RouteBaseController {
    [HttpGet]
    public IActionResult Get() => null;
}

public class DeepBaseController : Controller {
}

public class MiddleController : DeepBaseController {
}

public class IndirectController : MiddleController {
    [HttpGet]
    public IActionResult Show() => null;
}

public abstract class ActionBaseController : Controller {
    [HttpGet]
    public IActionResult Inherited() => null;
}

public class InheritedController : ActionBaseController {
    [HttpGet]
    public IActionResult Own() => null;
}

[Route("api/[controller]")]
public abstract class AttrBaseController : ControllerBase {
    [HttpGet]
    public IActionResult BaseGet() => null;
}

public class AttrChildController : AttrBaseController {
}

[Route("api/[controller]")]
public abstract class NonActionBaseController : ControllerBase {
    [HttpGet]
    [NonAction]
    public IActionResult Skipped() => null;
}

public class NonActionResultController : NonActionBaseController {
}
