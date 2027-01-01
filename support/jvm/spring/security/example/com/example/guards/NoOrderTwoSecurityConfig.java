package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class NoOrderTwoSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/unordered/**")
            .authorizeRequests()
            .anyRequest()
            .denyAll();
    }
}
