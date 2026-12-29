package com.example.routes;

import static io.quarkus.vertx.web.Route.HttpMethod.GET;
import static io.quarkus.vertx.web.Route.HttpMethod.POST;
import static io.quarkus.vertx.web.Route.HttpMethod.PUT;
import static io.quarkus.vertx.web.Route.HandlerType.FAILURE;

import io.quarkus.vertx.web.Route;
import io.quarkus.vertx.web.RouteBase;

@RouteBase(path = "/fruits")
public class FruitResource {
    @Route(methods = GET, path = "/:id")
    public void getSingle() { }

    @Route(methods = {GET, POST}, path = "/")
    public void listOrCreate() { }

    @Route(methods = PUT, path = "/")
    public void update() { }

    @Route(methods = GET, path = "/*")
    public void catchAll() { }

    @Route(methods = GET, path = "/err", type = FAILURE)
    public void errorWithVerb() { }

    @Route(path = "/*", type = FAILURE)
    public void error() { }

    @Route(path = "/missing")
    public void noVerb() { }
}
