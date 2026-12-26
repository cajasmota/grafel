namespace Web.Messaging;

public record CreateOrder(string Name);
public record CancelOrder(string Id);
public record OrderPlaced(string Id);
public record ShipOrder(string Id);
public record ReceiveAdr(DateTime Deadline);
