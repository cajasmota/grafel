package com.example.guards;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class LegacyController {
    @GetMapping("/legacy/orders")
    public String orders() { return "ok"; }

    @GetMapping("/legacy/orders/{id}")
    public String order(String id) { return id; }

    @GetMapping("/legacy/items/{id}")
    public String item(String id) { return id; }

    @GetMapping("/legacy/items/a")
    public String itemA() { return "a"; }

    @PostMapping("/legacy/orders/a/b")
    public String orderDetail() { return "ok"; }

    @GetMapping("/legacy/const")
    public String constant() { return "ok"; }

    @GetMapping("/legacy/user")
    public String user() { return "ok"; }

    @GetMapping("/legacy/roles")
    public String roles() { return "ok"; }

    @GetMapping("/legacy/access")
    public String access() { return "ok"; }

    @GetMapping("/legacy/request/42")
    public String request() { return "ok"; }

    @GetMapping("/legacy/local")
    public String local() { return "ok"; }

    @GetMapping("/legacy/role")
    public String role() { return "ok"; }

    @GetMapping("/legacy/ip")
    public String ip() { return "ok"; }

    @GetMapping("/legacy/open")
    public String open() { return "ok"; }

    @GetMapping("/legacy/public")
    public String publicOne() { return "ok"; }

    @GetMapping("/legacy/public2")
    public String publicTwo() { return "ok"; }

    @RequestMapping("/legacy/all")
    public String allVerbs() { return "ok"; }

    @RequestMapping("/legacy/mixed")
    public String mixedVerbs() { return "ok"; }
}
