package com.example.b;

import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class OwnSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/service-b/**")
            .authorizeRequests()
            .anyRequest()
            .denyAll();
    }
}
