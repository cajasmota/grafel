package com.acme;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "claims")
public class ClaimsProperties {
    private String lockTableName;

    public String getLockTableName() {
        return lockTableName;
    }
}
