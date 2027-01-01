package com.example.f;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class FController {
    @GetMapping("/service-f/open")
    public String open() { return "ok"; }
}
