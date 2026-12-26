package com.example.shop;

import org.springframework.data.jpa.repository.JpaRepository;

public interface BaseRepo<T> extends JpaRepository<T, Long> {
}
