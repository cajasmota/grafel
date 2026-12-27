package com.example.guards;

import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

@RestControllerAdvice
public class GlobalErrors {
    @ExceptionHandler(OrderMissing.class)
    public String missing(OrderMissing e) {
        return "missing";
    }
}

class OrderMissing extends RuntimeException {
}
