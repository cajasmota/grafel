import org.springframework.web.bind.annotation.*;

@RestController
public class OrderController {
  private final OrderService service;
  OrderController(OrderService s) { this.service = s; }
  @PostMapping("/orders")
  public void create() { service.create(); }
}
