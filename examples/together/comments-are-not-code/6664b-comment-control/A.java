import org.springframework.web.bind.annotation.*;
import org.springframework.kafka.annotation.KafkaListener;

@RestController
public class A {
  // @GetMapping("/commented")
  /* @KafkaListener(topics = "ghost") */
  @GetMapping("/real")
  public String m() { return "@GetMapping(\"/instring\")"; }
  @KafkaListener(topics = "real-topic")
  public void on(String s) {}
}
