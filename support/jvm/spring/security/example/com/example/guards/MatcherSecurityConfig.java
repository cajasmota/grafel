package com.example.guards;

import static org.springframework.security.web.util.matcher.AntPathRequestMatcher.antMatcher;

import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.web.util.matcher.AntPathRequestMatcher;
import org.springframework.security.web.util.matcher.OrRequestMatcher;
import org.springframework.security.web.util.matcher.PathPatternRequestMatcher;

@Configuration
public class MatcherSecurityConfig {
    public void healthChain(HttpSecurity http) throws Exception {
        http.securityMatcher(new OrRequestMatcher(AntPathRequestMatcher.antMatcher("/health/**"), AntPathRequestMatcher.antMatcher("/matcher-internal/**")))
            .authorizeRequests()
            .anyRequest()
            .permitAll();
    }

    public void objectChain(HttpSecurity http) throws Exception {
        http.securityMatcher("/obj/**")
            .authorizeHttpRequests(a -> a
                .requestMatchers(new AntPathRequestMatcher("/obj/a/**", "GET"), antMatcher(HttpMethod.POST, "/obj/b"), PathPatternRequestMatcher.withDefaults().matcher("/obj/c"))
                .hasRole("OBJ")
                .anyRequest()
                .authenticated());
    }

    public void singleChain(HttpSecurity http) throws Exception {
        http.securityMatcher(new AntPathRequestMatcher("/single/**"))
            .authorizeRequests()
            .anyRequest()
            .denyAll();
    }
}
