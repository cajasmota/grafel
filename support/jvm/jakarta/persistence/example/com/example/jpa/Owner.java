package com.example.jpa;

import jakarta.persistence.*;
import java.util.Collection;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Entity
class Owner {
    @Id Long id;

    @OneToMany(mappedBy = "owner")
    private List<Pet> pets;

    @OneToMany(mappedBy = "owner")
    private Collection<Pet> petCollection;

    @OneToOne
    private Profile profile;

    @ManyToMany
    private Set<Tag> tags;

    @ManyToMany
    private Map<String, Tag> tagMap;

    @ElementCollection
    private Set<Address> addresses;

    @Embedded
    private Address home;
}
