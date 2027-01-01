namespace Demo;

public record IntegrationEvent;
public record OrderCreated(string Id) : IntegrationEvent;
public record OrderShipped(string Id) : IntegrationEvent;

public interface IEventBus
{
    Task PublishAsync(IntegrationEvent @event);
}

public interface IIntegrationEventConsumer<T>
{
    Task Handle(T @event);
}

public class OrderCreatedConsumer : IIntegrationEventConsumer<OrderCreated>
{
    public Task Handle(IntegrationEvent @event) => Task.CompletedTask;
}

public class Sender
{
    private readonly IEventBus _bus;

    public Sender(IEventBus bus)
    {
        _bus = bus;
    }

    public async Task Send()
    {
        IntegrationEvent created = new OrderCreated("1");
        await _bus.PublishAsync(created);
        await _bus.PublishAsync(new OrderShipped("2"));
    }

    public async Task SendUnknown(IntegrationEvent unknown)
    {
        await _bus.PublishAsync(unknown);
    }
}

public class OtherBus
{
    public Task PublishAsync(OrderCreated @event) => Task.CompletedTask;
}

public class Lookalike
{
    public async Task Send(OtherBus bus)
    {
        await bus.PublishAsync(new OrderCreated("3"));
    }
}

public abstract class BaseConsumer<T> : IIntegrationEventConsumer<T>
{
    public abstract Task Handle(T @event);
}

public class ShippedConsumer : BaseConsumer<OrderShipped>
{
    public override Task Handle(OrderShipped @event) => Task.CompletedTask;
}

public class PackageSender
{
    private readonly External.Bus.IEventBus _bus;

    public PackageSender(External.Bus.IEventBus bus)
    {
        _bus = bus;
    }

    public async Task Send()
    {
        await _bus.PublishAsync(new OrderShipped("pkg"));
    }
}

public class PackageLookalike
{
    private readonly External.Bus.IOtherBus _bus;

    public PackageLookalike(External.Bus.IOtherBus bus)
    {
        _bus = bus;
    }

    public async Task Send()
    {
        await _bus.PublishAsync(new OrderCreated("pkg"));
    }
}

// Two generic classes that use the same letter for two types: the inner one counts.
public class BaseShadow<T> : IIntegrationEventConsumer<T>
{
    public virtual Task Handle(T message) { return Task.CompletedTask; }
}

public class MidShadow<T> : BaseShadow<OrderCreated> { }

public class FinalShadow : MidShadow<OrderShipped>
{
    public override Task Handle(OrderCreated message) { return Task.CompletedTask; }
}
