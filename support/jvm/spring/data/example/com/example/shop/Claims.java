package com.example.shop;

import javax.persistence.Entity;
import javax.persistence.Table;

@Entity
@Table(name = "claims")
public class Claims {
    private Long id;
    private Long shopTenantId;
}
