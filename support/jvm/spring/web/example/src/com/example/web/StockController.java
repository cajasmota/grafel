package com.example.web;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class StockController {
    @GetMapping("/levels/all")
    public String levels() { return "[]"; }

    @GetMapping("/items")
    public String items() { return "[]"; }

    @GetMapping("/not-ours")
    public String notOurs() { return "[]"; }
}
