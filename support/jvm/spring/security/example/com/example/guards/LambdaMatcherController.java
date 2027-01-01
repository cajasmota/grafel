package com.example.guards;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LambdaMatcherController {
    @GetMapping("/options/x")
    public String options() { return "ok"; }
}
