namespace Other;

class Cache {
    public void AddControllers() {
    }

    public void AddControllersWithViews() {
    }

    public void AddMvc() {
    }
}

class OtherRouter {
    public void MapDefaultControllerRoute() {
    }
}

class FakeEndpointRouteBuilder {
    public void MapDefaultControllerRoute() {
    }
}

class LocalBuilder {
    public WebApplication Build() => null;
}

class WebApplication {
    public static LocalBuilder CreateBuilder(string[] args) => null;

    public void MapDefaultControllerRoute() {
    }

    public void MapGet(string path, System.Func<string> handler) {
    }
}

class IServiceCollection {
    public void AddControllers() {
    }
}

class GateLookalike {
    public void Check(Cache cache, OtherRouter router, FakeEndpointRouteBuilder builder, WebApplication app, IServiceCollection services) {
        cache.AddControllers();
        cache.AddControllersWithViews();
        cache.AddMvc();
        router.MapDefaultControllerRoute();
        builder.MapDefaultControllerRoute();
        app.MapDefaultControllerRoute();
        services.AddControllers();
        var fakeBuilder = WebApplication.CreateBuilder(null);
        var fakeApp = fakeBuilder.Build();
        fakeApp.MapGet("/lookalike", () => "no");
        SomeLib.WebApplication fake = new SomeLib.WebApplication();
        fake.MapGet("/fake", () => "no");
        WebApplication.CreateBuilder(null).Build().MapGet("/chain", () => "no");
    }
}
