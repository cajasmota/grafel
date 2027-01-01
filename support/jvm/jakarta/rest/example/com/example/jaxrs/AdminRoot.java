package com.example.jaxrs;

import jakarta.ws.rs.*;

@Path("/admin")
public class AdminRoot {
    @Path("realms")
    public RealmsAdminResource getRealms() { return new RealmsAdminResource(); }

    @Path("shared-a")
    public SharedResource getSharedA() { return new SharedResource(); }

    @Path("shared-b")
    public SharedResource getSharedB() { return new SharedResource(); }

    @Path("keys")
    public KeysResource getKeys() { return new KeysResourceImpl(); }

    @Path("direct")
    public Class<DirectResource> direct() { return DirectResource.class; }

    @Path("self")
    public AdminRoot self() { return this; }

    @Path("ambiguous")
    public Object ambiguous(boolean one) {
        if (one) { return new RealmsAdminResource(); }
        return new RealmAdminResource();
    }
}
