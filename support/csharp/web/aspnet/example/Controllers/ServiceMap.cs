using Microsoft.Extensions.DependencyInjection;

namespace Web;

static class ServiceMap {
    public static void Map(IServiceCollection services) {
        services.AddControllers();
    }
}
