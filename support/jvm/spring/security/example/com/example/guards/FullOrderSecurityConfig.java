package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
@org.springframework.core.annotation.Order(1)
public class FullOrderSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/fullorder/**")
            .authorizeRequests()
            .anyRequest()
            .permitAll();
    }
}
