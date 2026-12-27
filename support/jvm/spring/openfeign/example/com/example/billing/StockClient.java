package com.example.billing;

import org.springframework.cloud.openfeign.FeignClient;
import org.springframework.web.bind.annotation.*;

@FeignClient(name = "stock", path = "/stock")
public interface StockClient {
    @GetMapping("/items/{id}")
    String item(@PathVariable("id") String id);
}
