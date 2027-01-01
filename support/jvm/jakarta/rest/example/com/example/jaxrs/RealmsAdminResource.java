package com.example.jaxrs;

import jakarta.ws.rs.*;

public class RealmsAdminResource {
    @Path("{realm: [0-9]+}")
    public RealmAdminResource getRealm(@PathParam("realm") String name) {
        return new RealmAdminResource();
    }
}
