package com.example.guards;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ScopeController {
    @GetMapping("/ordered/x")
    public String ordered() { return "ok"; }

    @GetMapping("/unordered/x")
    public String unordered() { return "ok"; }

    @GetMapping("/profiled/x")
    public String profiled() { return "ok"; }

    @GetMapping("/outside/x")
    public String outside() { return "ok"; }

    @GetMapping("/context/open")
    public String contextOpen() { return "ok"; }
}
