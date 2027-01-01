package com.example.guards;

import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;

@Configuration
public class LegacySecurityConfig {
    private static final String LEGACY_CONST = "/legacy/const";
    private static final String[] PUBLIC = {"/legacy/public", "/legacy/public2"};

    public void filterChain(HttpSecurity http, String dynamic) throws Exception {
        final String localPath = "/legacy/local";
        http.securityMatcher("/legacy/**", "/orders/**")
            .authorizeRequests()
            .antMatchers(HttpMethod.GET, "/legacy/orders")
            .permitAll()
            .mvcMatchers("/legacy/items/*")
            .hasRole("ADMIN")
            .requestMatchers("/legacy/items/{id}", "/legacy/orders/{id}")
            .authenticated()
            .antMatchers(HttpMethod.POST, "/legacy/orders/**")
            .denyAll()
            .antMatchers(LEGACY_CONST)
            .hasAnyAuthority("A", "B")
            .antMatchers("/legacy/user")
            .hasAuthority("USER")
            .antMatchers("/legacy/roles")
            .hasAnyRole("X", "Y")
            .antMatchers("/legacy/access")
            .access("hasRole('ADMIN')")
            .requestMatchers("/legacy/request/{id}")
            .authenticated()
            .antMatchers(localPath)
            .hasRole("LOCAL")
            .requestMatchers(PUBLIC)
            .permitAll()
            .antMatchers("/legacy/all")
            .authenticated()
            .antMatchers(HttpMethod.POST, "/legacy/mixed")
            .denyAll()
            .antMatchers("/legacy/role")
            .hasRole(dynamic)
            .antMatchers("/legacy/ip")
            .hasIpAddress("10.0.0.0/8")
            .antMatchers("/orders", "/orders/{id}")
            .permitAll()
            .antMatchers(dynamic)
            .hasAnyRole("X", "Y")
            .anyRequest()
            .hasAuthority("USER");
    }
}
