import org.springframework.web.client.RestTemplate;

public class App {
    RestTemplate rt = new RestTemplate();

    public String get() {
        return rt.getForObject(System.getenv("JAVA_API") + "/orders", String.class);
    }
}
