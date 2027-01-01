package com.example.jaxrs;

import jakarta.ws.rs.*;

public class RealmAdminResource {
    @GET
    @Path("clients")
    public String listClients() { return "clients"; }
}
