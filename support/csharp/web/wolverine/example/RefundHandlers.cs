using System.Threading.Tasks;

public record RefundOrder(int OrderId);

// Several commands in one class; a project includes the suffix in the discovery of its handlers.
public static class RefundHandlers {
    public static Task Handle(RefundOrder command) => Task.CompletedTask;
    public static Task Refund(RefundOrder command) => Task.CompletedTask;
}
