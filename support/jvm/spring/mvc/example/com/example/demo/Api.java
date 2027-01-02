package com.example.demo;

import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;

@RequestMapping(Api.PREFIX)
public interface Api<T> {
    String PREFIX = "/api";
    String LOOKUP = "/lookup";

    @GetMapping("/iface")
    String iface();

    @GetMapping(LOOKUP)
    String lookup(T id);
}
