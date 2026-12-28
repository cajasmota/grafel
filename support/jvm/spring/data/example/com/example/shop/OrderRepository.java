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

    @Query(value = "select a.* from billing.claim_audit a " + "inner join claim_log l on l.id = a.id", nativeQuery = true)
    List<Order> findHistory();

    @Modifying
    @Query(value = "update claim_log set status = 'x' where id = ?1", nativeQuery = true)
    void touchClaim(String id);

    @Query(value = """
        select o.* from orders o
        inner join customer c on c.id = o.customer
        """, nativeQuery = true)
    List<Order> joined();

    @Query(value = "delete from ghost_log", nativeQuery = false)
    void notNative();

    @Query(value = "select * from " + table, nativeQuery = true)
    List<Order> dynamicQuery(String table);

    @Query("select o from Order o where o.id = :id")
    void jpql(@Param("id") Long id);
}
