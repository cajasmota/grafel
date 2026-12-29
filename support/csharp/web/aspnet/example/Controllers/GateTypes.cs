using Microsoft.AspNetCore.Mvc;

namespace Web.GateTypes;

class Controller {
}

public class LocalController : Controller {
    public IActionResult Index() => null;

    [HttpGet]
    public IActionResult Foo() => null;
}

[Route("api/[controller]")]
public abstract class BaseApi {
    [HttpGet]
    public abstract IActionResult A();
}

public class ChildApi : BaseApi {
    public override IActionResult A() => null;
}
