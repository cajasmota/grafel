package com.example.shop;

import java.util.List;
import org.springframework.data.repository.Repository;

public interface GhostByRepository extends Repository<Ghost, Integer> {
    List<Ghost> findAll();
}
