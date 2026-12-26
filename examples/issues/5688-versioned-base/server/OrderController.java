import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/v1/orders")
public class OrderController {
  @GetMapping("/{id}")
  public String one(@PathVariable String id) { return id; }
}
