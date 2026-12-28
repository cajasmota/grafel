package com.example.shop.one;

import java.util.List;
import com.example.shop.BaseRepo;
import org.springframework.data.jpa.repository.Query;

public interface AccountRepository extends BaseRepo<Account> {
    @Query("select a from Account a")
    List<Account> all();
}
