import org.springframework.kafka.core.KafkaTemplate;

public class OrderProducer {
  private final KafkaTemplate<String, String> kafka;
  OrderProducer(KafkaTemplate<String, String> k) { kafka = k; }
  public void send() { kafka.send("orders.created", "x"); }
}
