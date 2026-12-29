using Microsoft.AspNetCore.Mvc;

namespace Other.Controllers;

public class NoGateController : Controller {
    [HttpGet]
    public IActionResult Index() => null;
}
