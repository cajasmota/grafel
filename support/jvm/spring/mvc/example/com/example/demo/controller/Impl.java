package com.example.demo.controller;

import com.example.demo.Api;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class Impl implements Api<String> {
    @Override public String iface() { return "iface"; }
    @Override public String lookup(String id) { return id; }
    public String lookup(int id) { return "overload"; }
}
