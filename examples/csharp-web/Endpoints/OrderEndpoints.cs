using Wolverine.Http;

namespace Web.Endpoints;

public class OrderEndpoints {
    [WolverineGet("/orders/{id}")]
    public string Get(int id) => "order";

    [WolverinePost("/orders")]
    public string Create(string name) => name;

    [WolverineDelete("/orders/{id:int}")]
    public void Delete(int id) { }

    [WolverinePut("/orders/{id}")]
    public void Replace(int id) { }

    [WolverinePatch("/orders/{id}")]
    public void Patch(int id) { }
}
