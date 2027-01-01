using Microsoft.Extensions.DependencyInjection;

namespace Shop.Infrastructure;

public class CostReports { public string Year() => "2026"; }

public static class Registration
{
    public static IServiceCollection AddInfrastructure(this IServiceCollection services)
    {
        services.AddScoped<Shop.Infrastructure.CostReports>();
        return services;
    }
}
