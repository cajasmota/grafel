import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api")
public class ArrController {
  @GetMapping(value = {"/a", "/b"})
  public String multi() { return "x"; }
}
