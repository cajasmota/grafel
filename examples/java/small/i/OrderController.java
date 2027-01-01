import org.springframework.web.bind.annotation.*;

@RequestMapping("/api")
@RestController
public class OrderController {
  @GetMapping("/orders")
  public String list() { return ""; }
}
