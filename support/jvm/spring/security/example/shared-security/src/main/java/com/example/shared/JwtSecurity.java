package com.example.shared;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.core.annotation.Order;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@ConditionalOnProperty(name = "app.security.mode", havingValue = "jwt", matchIfMissing = true)
public class JwtSecurity {
    @Bean
    @Order(1)
    public SecurityFilterChain publicChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/internal/**", "/health/**")
            .authorizeRequests()
            .anyRequest()
            .permitAll();
        return http.build();
    }

    @Bean
    @Order(2)
    public SecurityFilterChain protectedChain(HttpSecurity http) throws Exception {
        http.authorizeRequests()
            .requestMatchers("/reports/**")
            .permitAll()
            .anyRequest()
            .authenticated();
        return http.build();
    }
}
