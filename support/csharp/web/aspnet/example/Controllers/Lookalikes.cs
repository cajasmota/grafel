using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

public class AccountService {
    [HttpGet]
    public string Login() => "no";
}

public class StandaloneController {
    [HttpGet]
    public string Run() => "no";
}

public class NoSuffix : Controller {
    [HttpGet]
    public IActionResult Get() => "no suffix";
}
