package com.example.client;

import jakarta.ws.rs.*;
import org.eclipse.microprofile.rest.client.inject.RegisterRestClient;

@RegisterRestClient(configKey = "catalog")
@Path("/catalog")
public interface CatalogClient {
    @GET
    @Path("/items/{id}")
    String item(@PathParam("id") String id);

    @POST
    @Path("/items")
    String add(String body);
}
