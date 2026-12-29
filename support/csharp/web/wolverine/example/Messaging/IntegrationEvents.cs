using System.Threading.Tasks;

namespace Web.Messaging;

public record XEvent(string Id);

public interface IIntegrationEventHandler<T> {
    Task Handle(T @event);
}

public class XHandler : IIntegrationEventHandler<XEvent> {
    public Task Handle(XEvent e) => Task.CompletedTask;
}

public class BaseIntHandler : IIntegrationEventHandler<XEvent> {
    public virtual Task Handle(XEvent e) => Task.CompletedTask;
}

public class SubIntHandler : BaseIntHandler {
    public override Task Handle(XEvent e) => Task.CompletedTask;
}
