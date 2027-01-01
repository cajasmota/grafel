package com.example.guards;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LambdaController {
    @GetMapping("/lambda/open")
    public String open() { return "ok"; }

    @PostMapping("/lambda/items")
    public String create() { return "ok"; }

    @PostMapping("/lambda/items/{id}")
    public String update(String id) { return id; }

    @GetMapping("/lambda/other")
    public String other() { return "ok"; }
}
