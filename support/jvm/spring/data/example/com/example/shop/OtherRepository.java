package com.example.shop;

import java.util.List;
import org.example.data.Repository;

public interface OtherRepository extends Repository<Customer, Long> {
    List<Customer> findAll();
}
