package com.example.rest;

import io.quarkus.hibernate.orm.rest.data.panache.PanacheEntityResource;
import io.quarkus.rest.data.panache.ResourceProperties;

@ResourceProperties(rolesAllowed = "admin")
public interface AdminResource extends PanacheEntityResource<Person, Long> {
}
