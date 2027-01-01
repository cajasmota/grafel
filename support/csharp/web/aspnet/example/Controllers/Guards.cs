using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class RequireAdminAttribute : AuthorizeAttribute {
}

[Authorize]
public class GuardBaseController : Controller {
}

[Authorize(Roles = "Admin", Policy = "P")]
public class GrantsController : GuardBaseController {
    [HttpGet]
    public IActionResult List() => null;

    [AllowAnonymous]
    [HttpGet]
    public IActionResult Open() => null;

    [Authorize(Policy = "Action")]
    [HttpGet]
    public IActionResult Both() => null;
}

public class GrantsChildController : GrantsController {
    [HttpGet]
    public IActionResult Child() => null;
}

[RequireAdmin(Roles = "Admin")]
public class CustomGuardController : Controller {
    [HttpGet]
    public IActionResult Get() => null;
}

public class OpenLookalikeController : Controller {
    [HttpGet]
    public IActionResult Get() => null;
}

[Authorize]
[Route("api/guardroute")]
public class GuardRouteController : ControllerBase {
    [HttpGet]
    public IActionResult Get() => null;
}

public class AuditTagAttribute : Attribute {
}

[AuditTag]
[Route("api/tagged")]
public class TaggedController : ControllerBase {
    [AuditTag]
    [HttpGet]
    public IActionResult Get() => null;
}

[Authorize]
[AllowAnonymous]
[Route("api/openclass")]
public class OpenClassController : ControllerBase {
    [HttpGet]
    public IActionResult Get() => null;
}

[AllowAnonymous]
[Route("api/dup")]
public class DupOpenController : ControllerBase {
    [HttpGet]
    public IActionResult Get() => null;
}

[Authorize]
[Route("api/dup")]
public class DupClosedController : ControllerBase {
    [HttpGet]
    public IActionResult Get() => null;
}
