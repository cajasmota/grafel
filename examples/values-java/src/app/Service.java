package app;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.client.RestTemplate;
import app.Constants;

public class Service {
  @Value("${app.url}")
  private String url;
  private final String base;
  private Constants constants;
  private RestTemplate rest;

  public Service(String base) {
    this.base = base;
  }

  public String load() {
    send(this.url);
    send(this.constants);
    send(this.rest);
    send(this.base);
    send(Constants.ROOT);
    send(String.format("%s/%s", this.base, Constants.ROOT));
    send(new Service("/svc").base);
    return "";
  }

  public void send(Object value) {
  }

  public String fetchItems() {
    return rest.getForObject("/items", String.class);
  }

  public String fetchPath(String path) {
    return rest.getForObject(path, String.class);
  }

  public String useFetch() {
    return fetchPath("/orders");
  }
}
