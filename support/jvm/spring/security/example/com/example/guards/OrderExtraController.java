package com.example.guards;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class OrderExtraController {
    @GetMapping("/fullorder/x")
    public String full() { return "ok"; }

    @GetMapping("/precedence/x")
    public String precedence() { return "ok"; }
}
