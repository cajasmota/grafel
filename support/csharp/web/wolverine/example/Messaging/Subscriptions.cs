namespace Web.Messaging;

public record SubscribedEvent(string Id);

public class SubscribedReceiver {
    public void Handle(SubscribedEvent e) { }
}

public interface IMySubHandler {
    void Handle(SubscribedEvent e);
}

public static class SubscriptionSetup {
    public static void Setup(object builder) {
        builder.AddSubscription<SubscribedEvent, SubscribedReceiver>();
        builder.AddSubscription<SubscribedEvent, IMySubHandler>();
    }
}
