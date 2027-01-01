using Microsoft.AspNetCore.Authorization;
using Wolverine.Http;

namespace Orders;

public static class Policies { public const string Billing = "billing"; }

public static class GuardedEndpoints
{
    [Authorize]
    [WolverineGet("/guarded/one")]
    public static string One() => "1";

    [WolverinePost("/guarded/two")]
    [Authorize(Policy = Policies.Billing)]
    public static string Two() => "2";

    [WolverineGet("/guarded/open")]
    public static string Open() => "3";
}
