package com.example.demo.one;

import org.springframework.web.bind.annotation.GetMapping;

public interface OneApi {
    @GetMapping(Routes.PATH) String get();
}

class Routes {
    static final String PATH = "/one";
}
