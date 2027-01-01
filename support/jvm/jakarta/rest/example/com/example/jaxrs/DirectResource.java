package com.example.jaxrs;

import jakarta.ws.rs.*;

public class DirectResource {
    @GET
    @Path("go")
    public String go() { return "go"; }
}
