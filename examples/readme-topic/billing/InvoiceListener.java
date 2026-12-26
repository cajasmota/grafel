import org.springframework.kafka.annotation.KafkaListener;

public class InvoiceListener {
  @KafkaListener(topics = "invoices.created")
  public void on(String message) {}
}
