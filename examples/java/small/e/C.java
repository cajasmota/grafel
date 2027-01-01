import org.springframework.kafka.annotation.KafkaListener;

public class C {
  @KafkaListener(topics = "cache:orders:v1")
  public void on(String m) {}
}
