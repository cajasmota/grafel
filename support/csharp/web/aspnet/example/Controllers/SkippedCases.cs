using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public abstract class AbstractController : Controller {
    [HttpGet]
    public IActionResult Hidden() => null;
}

internal class InternalController : Controller {
    [HttpGet]
    public IActionResult Hidden() => null;
}

class DefaultController : Controller {
    [HttpGet]
    public IActionResult Hidden() => null;
}

public class GenericController<T> : Controller {
    [HttpGet]
    public IActionResult Hidden() => null;
}

public class StaticActionsController : Controller {
    [HttpGet]
    public static IActionResult StaticAction() => null;

    [HttpGet]
    public IActionResult Instance() => null;
}
