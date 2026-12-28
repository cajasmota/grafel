package com.example.shop;

import javax.persistence.Entity;
import javax.persistence.Table;

@Entity
@Table(name = "shop_tenants")
public class ShopTenant {
    private Long id;
    private String systemTenantId;
}
