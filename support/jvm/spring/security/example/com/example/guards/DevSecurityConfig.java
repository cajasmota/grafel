package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.context.annotation.Profile;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
@Profile("dev")
public class DevSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/profiled/**")
            .authorizeRequests()
            .anyRequest()
            .permitAll();
    }
}
