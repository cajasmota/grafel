package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class ContextSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/context/**")
            .authorizeRequests()
            .antMatchers("/app/context/open")
            .permitAll()
            .anyRequest()
            .denyAll();
    }
}
