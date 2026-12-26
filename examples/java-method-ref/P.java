import java.util.List;
public class P {
  void publish(String m) {}
  static int size(String m) { return 0; }
  void all(List<String> xs, Q q) { xs.forEach(this::publish); xs.stream().map(P::size); xs.forEach(q::take); xs.stream().map(Q::new); }
}
