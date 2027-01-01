package com.example.web;

import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;

public abstract class Base<T> {
    @PostMapping("/save")
    public T save(@RequestBody T body) {
        return body;
    }
}
