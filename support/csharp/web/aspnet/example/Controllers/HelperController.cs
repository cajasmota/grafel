using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class HelperController : Controller {
    public IActionResult Good() => null;

    private IActionResult Secret() => null;

    private IActionResult Hidden() => null;

    [NonAction]
    public IActionResult NotAction() => null;

    [HttpGet("template/{id}")]
    public IActionResult TemplateAction(int id) => null;
}
