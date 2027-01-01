using System.Threading;
using System.Threading.Tasks;
using Microsoft.AspNetCore.Mvc;

namespace Web.Controllers;

[ApiController]
[Route("api/contracts")]
public class ContractController : ControllerBase {
    [HttpPost]
    public async Task<ActionResult<OrderDto>> Create([FromBody] CreateOrderRequest request) => null;

    [HttpPost("default")]
    public OrderDto Default(CreateOrderRequest request) => null;

    [HttpPut]
    public OrderDto Update(CreateOrderRequest request) => null;

    [HttpPatch]
    public OrderDto Patch(UpdateOrderRequest request) => null;

    [HttpGet]
    public OrderDto Search(SearchOrders query) => null;

    [HttpGet("query-attr")]
    public OrderDto Query([FromQuery] SearchOrders query) => null;

    [HttpPost("form")]
    public OrderDto Form([FromForm] UpdateOrderRequest request) => null;

    [HttpPost("service")]
    public OrderDto Service([FromServices] OrderService service, [FromRoute] int id, CancellationToken token, IOrderLookup lookup) => null;

    [HttpGet("produced")]
    [ProducesResponseType(typeof(OrderDto), 200)]
    public string Produced() => "ok";

    [HttpGet("produced-generic")]
    [ProducesResponseType<UpdateOrderRequest>(201)]
    public string ProducedGeneric() => "ok";

    [HttpGet("error")]
    [ProducesResponseType(typeof(OrderDto), 400)]
    public string Error() => "no";

    [HttpGet("page")]
    public Page<OrderDto> Page() => null;

    [HttpGet("paged")]
    public ActionResult<Page<OrderDto>> Paged() => null;
}
