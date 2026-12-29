package com.example.shop;

import java.util.List;
import com.example.shop.custom.Repository;

public interface LocalRepository extends Repository<Customer, Long> {
    List<Customer> findAll();
}
