namespace Web.Messaging;

public static class ShipOrderSender {
    public static async Task Send(IMessageBus bus) {
        await bus.SendAsync(new ShipOrder(1));
    }
}
