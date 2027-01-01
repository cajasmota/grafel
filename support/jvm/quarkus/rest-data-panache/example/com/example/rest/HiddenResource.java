package com.example.rest;

import io.quarkus.hibernate.orm.rest.data.panache.PanacheRepositoryResource;
import io.quarkus.rest.data.panache.MethodProperties;
import io.quarkus.rest.data.panache.ResourceProperties;

@ResourceProperties(path = "hidden")
public interface HiddenResource extends PanacheRepositoryResource<HiddenRepository, Hidden, Long> {

    @MethodProperties(exposed = false)
    boolean delete(Long id);
}
