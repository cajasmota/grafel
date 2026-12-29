package com.example.shop;

import java.util.List;
import org.springframework.data.repository.Repository;

public interface VetRepository extends Repository<Vet, Integer> {
    List<Vet> findAll();
}
