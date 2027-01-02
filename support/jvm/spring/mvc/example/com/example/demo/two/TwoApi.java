package com.example.demo.two;

import org.springframework.web.bind.annotation.GetMapping;

public interface TwoApi {
    @GetMapping(Routes.PATH) String get();
}

class Routes {
    static final String PATH = "/two";
}
