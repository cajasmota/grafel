package com.example.demo.controller;

import com.example.demo.one.OneApi;
import com.example.demo.two.TwoApi;
import org.springframework.web.bind.annotation.RestController;

@RestController
class OneController implements OneApi {
    @Override public String get() { return "one"; }
}

@RestController
class TwoController implements TwoApi {
    @Override public String get() { return "two"; }
}
