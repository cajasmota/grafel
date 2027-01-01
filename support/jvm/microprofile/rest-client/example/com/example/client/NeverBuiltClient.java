package com.example.client;

import jakarta.ws.rs.*;

@Path("/never")
public interface NeverBuiltClient {
    @POST
    @Path("/run")
    String run();
}
