using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

[Route("api/[controller]")]
public class BaseAttrOvController : ControllerBase {
    [HttpGet]
    public virtual IActionResult A() => null;
}

public class ChildAttrOvController : BaseAttrOvController {
    public override IActionResult A() => null;
}

public class ChildNAAttrController : BaseAttrOvController {
    [NonAction]
    public override IActionResult A() => null;
}

public class BaseConvController : Controller {
    [HttpGet]
    public virtual IActionResult A() => null;

    public virtual IActionResult B() => null;

    [HttpGet("templated")]
    public virtual IActionResult C() => null;
}

public class ChildConvController : BaseConvController {
    public override IActionResult A() => null;

    public override IActionResult B() => null;

    public override IActionResult C() => null;
}
