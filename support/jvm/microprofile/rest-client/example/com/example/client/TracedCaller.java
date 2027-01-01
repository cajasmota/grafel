package com.example.client;

import jakarta.ws.rs.*;
import org.eclipse.microprofile.rest.client.RestClientBuilder;

@Path("/")
public class TracedCaller {
    private final ResourceClient field = RestClientBuilder.newBuilder().baseUri("http://localhost").build(ResourceClient.class);

    @GET
    @Path("/chain")
    public String chain() {
        return RestClientBuilder.newBuilder().baseUri("http://localhost").build(ResourceClient.class).hello();
    }

    @GET
    @Path("/variable")
    public String variable() {
        ResourceClient client = RestClientBuilder.newBuilder().baseUri("http://localhost").build(ResourceClient.class);
        return client.hello();
    }

    @GET
    @Path("/field")
    public String useField() {
        return field.hello();
    }

    @GET
    @Path("/inherited")
    public String inherited() {
        return RestClientBuilder.newBuilder().baseUri("http://localhost").build(ChildClient.class).p();
    }

    @GET
    @Path("/implemented")
    public String implemented() {
        return RestClientBuilder.newBuilder().baseUri("http://localhost").build(ImplementedClient.class).ping();
    }

    @GET
    @Path("/unknown")
    public String unknown() {
        RestClientBuilder.newBuilder().baseUri("http://localhost").build(NotKnown.class);
        return "none";
    }
}
