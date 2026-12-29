namespace Demo;

public record IntegrationEvent;

public record OrderStartedIntegrationEvent(string UserId) : IntegrationEvent;
public record ProductPriceChangedIntegrationEvent(int ItemId, decimal Price) : IntegrationEvent;
public record OrderPaymentSucceededIntegrationEvent(int OrderId) : IntegrationEvent;
public record OrderPaymentFailedIntegrationEvent(int OrderId) : IntegrationEvent;
public record OrderStockRejectedIntegrationEvent(int OrderId) : IntegrationEvent;
public record OrderStockConfirmedIntegrationEvent(int OrderId) : IntegrationEvent;

public record OrderPlacedEvent(string Name);

public class IntegrationEventLogEntry
{
    public IntegrationEvent IntegrationEvent { get; set; }
}
