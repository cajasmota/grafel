package com.example.shop.query;

import java.util.List;
import com.example.shop.two.Account;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.CrudRepository;

public interface ImportedAccountRepository extends CrudRepository<Account, Long> {
    @Query("select a from Account a where a.id = :id")
    List<Account> byId(Long id);
}
