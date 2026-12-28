package com.example.shop;

import java.util.List;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

public interface ClaimsRepository extends BaseRepo<Claims> {
    @Query("select c from Claims c inner join ShopTenant ct on c.id = ct.claims.id where ct.systemTenantId = :tenantId")
    List<Claims> byTenant(@Param("tenantId") Long tenantId);

    @Modifying
    @Query("update Claims c set c.deleted = true")
    void deleteAll();

    @Query("select c from Claims c join fetch c.shopTenant ct where c.id = :id")
    Claims byId(@Param("id") Long id);

    @Query(value = "select * from claims where id = ?1", nativeQuery = true)
    Claims nativeById(Long id);

    @Query(value = "select * from Claims where id = 1", nativeQuery = true)
    Claims nativeUpper();

    @Query("select t from ShopTenant t where t.systemTenantId = :tenantId")
    List<ShopTenant> tenants(@Param("tenantId") String tenantId);
}
