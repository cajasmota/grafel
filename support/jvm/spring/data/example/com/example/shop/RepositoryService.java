package com.example.shop;

import java.util.List;

public class RepositoryService {
    private final VetRepository vets;
    private final LocalRepository local;
    private final OtherRepository other;
    private final GhostByRepository ghosts;

    public RepositoryService(VetRepository vets, LocalRepository local, OtherRepository other, GhostByRepository ghosts) {
        this.vets = vets;
        this.local = local;
        this.other = other;
        this.ghosts = ghosts;
    }

    public List<Vet> allVets() {
        return vets.findAll();
    }

    public List<Customer> allLocal() {
        return local.findAll();
    }

    public List<Customer> allOther() {
        return other.findAll();
    }

    public List<Ghost> allGhosts() {
        return ghosts.findAll();
    }
}
