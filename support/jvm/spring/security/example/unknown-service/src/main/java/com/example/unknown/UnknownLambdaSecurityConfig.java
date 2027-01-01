package com.example.unknown;

import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class UnknownLambdaSecurityConfig {
    public void filterChain(HttpSecurity http) throws Exception {
        http.securityMatcher(request -> request.getRequestURI().startsWith("/unknown/**"))
            .authorizeRequests()
            .anyRequest()
            .permitAll();
    }
}
