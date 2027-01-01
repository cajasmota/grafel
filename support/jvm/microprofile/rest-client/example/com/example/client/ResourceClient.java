package com.example.client;

import jakarta.ws.rs.*;

@Path("/")
public interface ResourceClient {
    @GET
    @Path("/hello")
    String hello();
}
