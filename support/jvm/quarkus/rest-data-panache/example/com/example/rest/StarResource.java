package com.example.rest;

import io.quarkus.hibernate.orm.rest.data.panache.*;

public interface StarResource extends PanacheRepositoryResource<PlainRepository, Person, Long> {
}
