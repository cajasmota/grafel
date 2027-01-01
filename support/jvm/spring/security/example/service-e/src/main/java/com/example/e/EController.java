package com.example.e;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class EController {
    @GetMapping("/service-e/open")
    public String open() { return "ok"; }
}
