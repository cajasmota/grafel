package com.example.client;

import jakarta.ws.rs.*;

@Path("/parent")
public interface ParentClient {
    @GET
    @Path("/p")
    String p();
}
