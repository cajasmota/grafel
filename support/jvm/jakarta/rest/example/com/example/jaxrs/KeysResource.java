package com.example.jaxrs;

import jakarta.ws.rs.*;

public interface KeysResource {
    @GET
    @Path("list")
    String listKeys();
}
