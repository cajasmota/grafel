import org.springframework.web.client.RestTemplate;

public class OrderClient {
  static final String BASE = "/api/v1";
  RestTemplate rest;
  public String load(String id) {
    return rest.getForObject(BASE + "/orders/" + id, String.class);
  }
}
