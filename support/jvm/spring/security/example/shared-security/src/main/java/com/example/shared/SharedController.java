package com.example.shared;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class SharedController {
    @GetMapping("/shared/data")
    public String data() { return "ok"; }
}
