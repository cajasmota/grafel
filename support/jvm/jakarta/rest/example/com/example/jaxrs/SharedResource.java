package com.example.jaxrs;

import jakarta.ws.rs.*;

public class SharedResource {
    @GET
    @Path("ping")
    public String ping() { return "pong"; }
}
