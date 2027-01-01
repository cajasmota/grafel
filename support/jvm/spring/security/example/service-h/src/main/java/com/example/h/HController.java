package com.example.h;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class HController {
    @GetMapping("/service-h/open")
    public String open() { return "ok"; }
}
