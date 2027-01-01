package com.example.jaxrs;

import jakarta.ws.rs.*;

public class OrphanResource {
    @GET
    @Path("orphan")
    public String hidden() { return "hidden"; }
}
