using Wolverine;

namespace Web.Messaging;

public class OrderPublisher {
    private readonly IMessageBus bus;

    public OrderPublisher(IMessageBus bus) {
        this.bus = bus;
    }

    public void Publish(string id) {
        bus.PublishAsync(new OrderPlaced(id));
        this.bus.SendAsync(new ShipOrder(id));
        bus.InvokeAsync(new CancelOrder(id));
    }
}
