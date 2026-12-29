package com.example.routes;

public class Lookalike {
    @Route(methods = "GET", path = "/not-a-vertx-route")
    public void fake() { }
}
