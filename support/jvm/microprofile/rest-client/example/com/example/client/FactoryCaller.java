package com.example.client;

import jakarta.ws.rs.*;

@Path("/")
public class FactoryCaller {
    @GET
    @Path("/factory")
    public String chain() {
        return Factory.builder().baseUri("http://localhost").build(FactoryClient.class).go();
    }
}
