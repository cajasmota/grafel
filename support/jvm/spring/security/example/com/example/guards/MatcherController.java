package com.example.guards;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class MatcherController {
    @GetMapping("/health/ping")
    public String health() { return "ok"; }

    @GetMapping("/matcher-internal/x")
    public String matcherInternal() { return "ok"; }

    @GetMapping("/obj/a/one")
    public String objA() { return "ok"; }

    @PostMapping("/obj/b")
    public String objB() { return "ok"; }

    @GetMapping("/obj/c")
    public String objC() { return "ok"; }

    @GetMapping("/single/x")
    public String single() { return "ok"; }
}
