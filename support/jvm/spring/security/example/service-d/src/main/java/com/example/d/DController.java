package com.example.d;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class DController {
    @GetMapping("/service-d/open")
    public String open() { return "ok"; }
}
