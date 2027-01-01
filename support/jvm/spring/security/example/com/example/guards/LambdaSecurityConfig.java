package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class LambdaSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/lambda/**")
            .authorizeHttpRequests(a -> a
                .requestMatchers("/lambda/open")
                .permitAll()
                .requestMatchers(HttpMethod.POST, "/lambda/items", "/lambda/items/**")
                .hasRole("CLERK")
                .anyRequest()
                .authenticated());
    }
}
