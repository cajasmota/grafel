package com.example.api;

import jakarta.ws.rs.GET;
import jakarta.ws.rs.Path;

@Path("/catalog")
public class Jaxish {
    @GET
    public String root() { return "x"; }
}
