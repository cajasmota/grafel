package com.example.client;

import jakarta.ws.rs.*;

@Path("/server")
public interface ImplementedClient {
    @GET
    @Path("/ping")
    String ping();
}

class ImplementedClientImpl implements ImplementedClient {
    public String ping() { return "pong"; }
}
