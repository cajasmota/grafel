package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
@Order(Ordered.LOWEST_PRECEDENCE)
public class LowestSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/precedence/**")
            .authorizeRequests()
            .anyRequest()
            .denyAll();
    }
}
