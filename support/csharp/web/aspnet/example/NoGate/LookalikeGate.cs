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

class GateLookalike {
    public void Check(Cache cache, OtherRouter router, FakeEndpointRouteBuilder builder) {
        cache.AddControllers();
        cache.AddControllersWithViews();
        cache.AddMvc();
        router.MapDefaultControllerRoute();
        builder.MapDefaultControllerRoute();
    }
}
