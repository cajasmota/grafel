package com.example.routes;

import io.quarkus.vertx.web.Route;

import static io.quarkus.vertx.web.Route.HttpMethod.GET;

public class PlainRoute {
    @Route(methods = GET, path = "/hello")
    void hello() { }
}
