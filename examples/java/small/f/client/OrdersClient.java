package client;
import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestMethod;

@FeignClient(path = "/orders")
public interface OrdersClient {
  @GetMapping({"/a", "/b"}) String list();
  @RequestMapping(method = {RequestMethod.GET, RequestMethod.POST}, path = "/submit") String submit();
}
