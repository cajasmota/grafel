package com.example.shared;

import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class SharedSecurityConfig {
    @Order(1)
    public void publicChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/internal/**")
            .authorizeRequests()
            .anyRequest()
            .permitAll();
    }

    public void apiChain(HttpSecurity http) throws Exception {
        http.authorizeRequests()
            .anyRequest()
            .authenticated();
    }
}
