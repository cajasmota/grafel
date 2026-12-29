namespace Web;

public static class Handlers {
    public static string Ping() => "pong";
}

public class Routes {
    public void MapPost(string path, System.Func<string> handler) {}
}
