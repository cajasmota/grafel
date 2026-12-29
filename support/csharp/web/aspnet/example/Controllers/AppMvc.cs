using Microsoft.AspNetCore.Builder;

namespace Web;

static class AppMvc {
    public static void Map(WebApplication app) {
        app.MapDefaultControllerRoute();
    }
}
