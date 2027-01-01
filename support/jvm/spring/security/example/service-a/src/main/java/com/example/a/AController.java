package com.example.a;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class AController {
    @GetMapping("/service-a/open")
    public String open() { return "ok"; }

    @GetMapping("/service-a/admin")
    public String admin() { return "ok"; }

    @GetMapping("/orders/{id}")
    public String order(String id) { return id; }

    @GetMapping("/internal/x")
    public String internal() { return "ok"; }

    @GetMapping("/reports/x")
    public String report() { return "ok"; }
}
