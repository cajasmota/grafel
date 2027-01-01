package com.example.jpa;

import jakarta.persistence.*;

@Entity
class Pet {
    @Id Long id;

    @ManyToOne(fetch = FetchType.LAZY)
    private Owner owner;

    @ManyToOne(fetch = FetchType.LAZY)
    private Owner backupOwner;

    @ManyToOne(targetEntity = Owner.class)
    private Named namedOwner;

    @ManyToOne
    private Named named;

    private Owner plainOwner;

    private Profile viaGetter;

    @OneToOne
    public Profile getViaGetter() {
        return viaGetter;
    }
}
