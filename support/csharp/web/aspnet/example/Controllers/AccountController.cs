using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class AccountController : Controller {
    [HttpGet]
    public IActionResult Login() => null;

    [HttpPost]
    public IActionResult Login(string user) => null;

    public IActionResult Logout() => null;
}
