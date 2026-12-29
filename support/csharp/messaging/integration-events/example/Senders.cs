using System.Threading.Tasks;

namespace Demo;

public interface IEventBus
{
    Task PublishAsync(IntegrationEvent @event);
}

public interface IOrderingIntegrationEventService
{
    Task AddAndSaveEventAsync(IntegrationEvent evt);
    Task PublishThroughEventBusAsync(IntegrationEvent evt);
    Task SendAsync(object extra, IntegrationEvent evt);
    IntegrationEvent Resolve();
}

public class UpdateItemHandler
{
    private readonly IEventBus _eventBus;
    private readonly IOrderingIntegrationEventService _service;
    private readonly IntegrationEventLogEntry _log;

    public UpdateItemHandler(IEventBus eventBus, IOrderingIntegrationEventService service, IntegrationEventLogEntry log)
    {
        _eventBus = eventBus;
        _service = service;
        _log = log;
    }

    public async Task UpdateItem(int itemId)
    {
        var priceChangedEvent = new ProductPriceChangedIntegrationEvent(itemId, 10m);
        await _service.AddAndSaveEventAsync(priceChangedEvent);
    }

    public async Task PublishDirect()
    {
        var integrationEvent = new ProductPriceChangedIntegrationEvent(1, 2m);
        await _eventBus.PublishAsync(integrationEvent);
    }

    public async Task PublishInline()
    {
        await _eventBus.PublishAsync(new OrderStartedIntegrationEvent("user"));
    }

    public async Task PublishFirstOfTwo()
    {
        IntegrationEvent first = new OrderStartedIntegrationEvent("first");
        IntegrationEvent second = new ProductPriceChangedIntegrationEvent(2, 3m);
        await _eventBus.PublishAsync(first);
    }

    public async Task PublishFake()
    {
        var fake = new OrderPlacedEvent("x");
        IntegrationEvent real = new OrderStartedIntegrationEvent("real");
        await _eventBus.PublishAsync(fake);
    }

    public async Task PublishBranches(bool flag)
    {
        IntegrationEvent integrationEvent;
        var unrelatedIntegrationEvent = new OrderStockRejectedIntegrationEvent(9);
        if (flag)
        {
            integrationEvent = new OrderPaymentSucceededIntegrationEvent(1);
        }
        else
        {
            integrationEvent = new OrderPaymentFailedIntegrationEvent(1);
        }
        await _eventBus.PublishAsync(integrationEvent);
    }

    public async Task PublishTernary(bool stock)
    {
        var confirmedIntegrationEvent = stock
            ? (IntegrationEvent)new OrderStockRejectedIntegrationEvent(1)
            : new OrderStockConfirmedIntegrationEvent(1);
        var unrelatedIntegrationEvent = new OrderStartedIntegrationEvent("unrelated");
        await _service.PublishThroughEventBusAsync(confirmedIntegrationEvent);
    }

    public async Task PublishInlineCast()
    {
        await _eventBus.PublishAsync((IntegrationEvent)new OrderPaymentFailedIntegrationEvent(1));
    }

    public async Task PublishInlineTernary(bool flag)
    {
        await _eventBus.PublishAsync(flag
            ? new OrderPaymentSucceededIntegrationEvent(1)
            : new OrderPaymentFailedIntegrationEvent(1));
    }

    public async Task PublishCastThenOther()
    {
        var castEvent = (IntegrationEvent)new ProductPriceChangedIntegrationEvent(3, 4m);
        var unrelated = new OrderStartedIntegrationEvent("unrelated");
        await _eventBus.PublishAsync(castEvent);
    }

    public async Task PublishUnknown(IntegrationEvent unknownEvent)
    {
        await _eventBus.PublishAsync(unknownEvent);
    }

    public async Task PublishStored()
    {
        await _eventBus.PublishAsync(_log.IntegrationEvent);
    }

    public async Task Lookalike()
    {
        await _eventBus.PublishAsync(new OrderPlacedEvent("x"));
        await _service.AddAndSaveEventAsync("text");
        await _service.AddAndSaveEventAsync(new OrderPlacedEvent("y"));
    }

    public async Task ReturnValue()
    {
        await _eventBus.PublishAsync(_service.Resolve());
    }

    public async Task PublishNamed()
    {
        await _service.SendAsync(evt: new OrderStartedIntegrationEvent("named"), extra: 1);
    }

    public async Task PublishConcreteParam(OrderStartedIntegrationEvent evt)
    {
        await _eventBus.PublishAsync(evt);
    }

    public async Task PublishSwitch(int kind)
    {
        IntegrationEvent integrationEvent;
        switch (kind)
        {
            case 1:
                integrationEvent = new OrderPaymentSucceededIntegrationEvent(1);
                break;
            case 2:
                integrationEvent = new OrderPaymentFailedIntegrationEvent(1);
                break;
            default:
                integrationEvent = new OrderStartedIntegrationEvent("default");
                break;
        }
        await _eventBus.PublishAsync(integrationEvent);
    }

    public async Task PublishWhile(bool flag)
    {
        IntegrationEvent integrationEvent = new OrderStartedIntegrationEvent("start");
        while (flag)
        {
            integrationEvent = new OrderPaymentFailedIntegrationEvent(1);
            flag = false;
        }
        await _eventBus.PublishAsync(integrationEvent);
    }

    public async Task PublishFor()
    {
        IntegrationEvent integrationEvent = new OrderStartedIntegrationEvent("start");
        for (int i = 0; i < 1; i++)
        {
            integrationEvent = new OrderPaymentSucceededIntegrationEvent(i);
        }
        await _eventBus.PublishAsync(integrationEvent);
    }

    public async Task PublishExtension()
    {
        await _eventBus.ExtSaveAsync(new OrderStartedIntegrationEvent("ext"));
    }

    public async Task PublishExtensionNamed()
    {
        await _eventBus.ExtSendAsync(evt: new OrderPaymentFailedIntegrationEvent(1), extra: 2);
    }

    public async Task PublishQualifiedParam(Other.IntegrationEvent evt)
    {
        await _eventBus.PublishAsync(evt);
    }

    public async Task PublishQualifiedInline()
    {
        await _eventBus.PublishAsync(new Other.OrderNsIntegrationEvent(1));
    }

    public async Task PublishAsExpression()
    {
        await _eventBus.PublishAsync(new OrderPaymentSucceededIntegrationEvent(1) as IntegrationEvent);
    }
}

public static class EventBusExtensions
{
    public static Task ExtSaveAsync(this IEventBus bus, IntegrationEvent evt)
    {
        return Task.CompletedTask;
    }

    public static Task ExtSendAsync(this IEventBus bus, object extra, IntegrationEvent evt)
    {
        return Task.CompletedTask;
    }
}
