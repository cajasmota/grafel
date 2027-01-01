package com.example.rest;

import io.quarkus.hibernate.orm.rest.data.panache.PanacheRepositoryResource;

import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;

public interface PlainResource extends PanacheRepositoryResource<PlainRepository, Person, Long> {
}

@Path("plain")
class ManualPlain {
    @GET
    void list() {
    }
}
