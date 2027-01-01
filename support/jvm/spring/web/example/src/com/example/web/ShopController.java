package com.example.web;

import java.util.List;
import java.util.Map;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.ModelAttribute;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class ShopController {
    @PostMapping("/owners")
    public String createOwner(@ModelAttribute OwnerForm form) {
        return "ok";
    }

    @PostMapping("/orders")
    public void createOrder(@RequestBody OrderBody body) {
    }

    @PostMapping("/big")
    public void createBig(@RequestBody BigBody body) {
    }

    @GetMapping("/pets")
    public ResponseEntity<List<Pet>> pets() {
        return null;
    }

    @GetMapping("/counts")
    public Map<String, Object> counts() {
        return Map.of();
    }

    @GetMapping("/owners/{id}")
    public String owner(@PathVariable OwnerForm form) {
        return "x";
    }

    @PostMapping("/search")
    public void search(SearchForm form) {
    }
}
