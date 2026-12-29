using MediatR;
using System.Threading;
using System.Threading.Tasks;

namespace Web.Messaging;

public record CreateOrderCommand(string Name);

public class CreateOrderCommandHandler : IRequestHandler<CreateOrderCommand, bool> {
    public Task<bool> Handle(CreateOrderCommand command, CancellationToken cancellationToken) {
        return Task.FromResult(true);
    }
}

public abstract class BaseCommandHandler<T> : IRequestHandler<T, bool> {
    public abstract Task<bool> Handle(T request, CancellationToken cancellationToken);
}

public class CancelOrderCommandHandler : BaseCommandHandler<CreateOrderCommand> {
    public override Task<bool> Handle(CreateOrderCommand command, CancellationToken cancellationToken) {
        return Task.FromResult(true);
    }
}

public record MediatedCommand(string Name);

public abstract class MediatedBaseHandler : RequestHandler<MediatedCommand, bool> {
    public Task<bool> Handle(MediatedCommand command, CancellationToken cancellationToken) {
        return Task.FromResult(true);
    }
}
