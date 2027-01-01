package com.example.b;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class BController {
    @GetMapping("/service-b/open")
    public String open() { return "ok"; }
}
