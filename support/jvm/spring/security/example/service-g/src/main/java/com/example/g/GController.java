package com.example.g;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class GController {
    @GetMapping("/service-g/open")
    public String open() { return "ok"; }
}
