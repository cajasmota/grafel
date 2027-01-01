package com.example.unknown;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class UnknownLambdaController {
    @GetMapping("/unknown/x")
    public String unknown() { return "ok"; }
}
