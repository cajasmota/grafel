package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class LambdaMatcherSecurityConfig {
    public void optionsChain(HttpSecurity http) throws Exception {
        http.securityMatcher(request -> request.getMethod().equals("OPTIONS"))
            .authorizeRequests()
            .anyRequest()
            .permitAll();
    }
}
