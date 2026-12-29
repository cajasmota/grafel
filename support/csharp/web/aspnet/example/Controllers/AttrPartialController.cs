using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

[Route("api/[controller]")]
public partial class AttrPartialController : ControllerBase {
    [HttpGet]
    public IActionResult P() => null;
}
