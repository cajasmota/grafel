package com.example.client;

import jakarta.ws.rs.*;

@Path("/factory")
public interface FactoryClient {
    @GET
    @Path("/go")
    String go();
}
