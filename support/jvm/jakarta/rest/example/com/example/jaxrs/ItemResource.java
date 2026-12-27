package com.example.jaxrs;

import jakarta.ws.rs.*;

@Path("/items")
public class ItemResource {
    @GET
    @Path("/{id}")
    public String get(@PathParam("id") String id) { return id; }

    @POST
    public String add(String body) { return body; }
}
