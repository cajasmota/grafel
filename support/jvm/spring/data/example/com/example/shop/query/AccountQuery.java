package com.example.shop.query;

import java.util.List;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.CrudRepository;

public interface AccountQuery extends CrudRepository<Object, Long> {
    @Query("select a from Account a")
    List<Object> all();
}
