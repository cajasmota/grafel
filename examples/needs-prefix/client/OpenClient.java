package client;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.GetMapping;

@FeignClient(path = "")
public interface OpenClient {
  @GetMapping("/{id}") String one();
}
