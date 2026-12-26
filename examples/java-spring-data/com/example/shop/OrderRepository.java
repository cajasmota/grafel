package com.example.shop;

import java.util.List;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface OrderRepository extends BaseRepo<Order> {
    List<Order> findByCustomer(String customer);

    @Query("select o from Order o where o.status = :status")
    List<Order> findByStatus(@Param("status") String status);

    @Query(value = "select * from orders where status = ?1", nativeQuery = true)
    List<Order> nativeByStatus(String status);

    @Modifying
    @Query("update Order o set o.status = :status where o.customer = :customer")
    void archive(@Param("customer") String customer, @Param("status") String status);

    Order saveOrder(Order order);
}
