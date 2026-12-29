package com.example.routes;

import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;

@Retention(RetentionPolicy.RUNTIME)
public @interface Route {
    String value() default "";
}
class LookalikeRouteUser {
    @Route("/not-vertx")
    void fake() { }
}
