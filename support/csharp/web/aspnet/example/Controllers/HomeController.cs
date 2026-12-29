using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class HomeController : Controller {
    public IActionResult Index() => null;

    [HttpGet]
    public IActionResult About() => null;
}
