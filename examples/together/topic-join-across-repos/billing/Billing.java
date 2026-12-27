import org.springframework.kafka.annotation.KafkaListener;

public class Billing {
  @KafkaListener(topics = "orders.created")
  public void on(String m) {}
}
