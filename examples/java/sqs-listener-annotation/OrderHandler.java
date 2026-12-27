import io.awspring.cloud.sqs.annotation.SqsListener;

public class OrderHandler {
  private final Service s;
  OrderHandler(Service s) { this.s = s; }
  @SqsListener("orders")
  public void on(String body) { s.handle(); }
}
