package app;

public class OrderBuilder {
  private String name;
  private String path;

  public static OrderBuilder builder() {
    return new OrderBuilder();
  }

  public OrderBuilder name(String n) {
    this.name = n;
    return this;
  }

  public OrderBuilder path(String p) {
    this.path = p;
    return this;
  }

  public String build() {
    return name + path;
  }

  public void use() {
    send(OrderBuilder.builder().name("orders").path("/items").build());
  }

  public void send(Object value) {
  }
}
