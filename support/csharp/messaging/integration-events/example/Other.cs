namespace Other
{
    public record IntegrationEvent;
    public record OrderNsIntegrationEvent(int Id) : IntegrationEvent;
}
