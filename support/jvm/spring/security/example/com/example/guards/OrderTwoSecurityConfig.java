package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class OrderTwoSecurityConfig {
    @Order(2)
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/ordered/**")
            .authorizeRequests()
            .anyRequest()
            .denyAll();
    }
}
