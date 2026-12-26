import java.util.List;
public class P {
  void publish(String m) {}
  void all(List<String> xs) { xs.forEach(this::publish); }
}
