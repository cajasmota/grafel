# Spring Security depth check

Checked 2026-12-31. This is a bounded inventory of Spring Security forms in the
public Java projects available for this check, plus the current support fixture.
No program, support rule or example is changed by this task.

Scope and counting rule:
- **P** is a public Spring sample project (50 tracked `.java` files).
- **Q** is a public Quarkus quickstart collection (649 tracked `.java` files, plus
  a few unsupported `.kt` files). Its Spring compatibility sample imports Spring
  Security annotations, and its `security-*` quickstarts provide Jakarta security
  annotation examples.
- **F** is the current support fixture `support/jvm/spring/security/example`
  (5 `.java` files). F is shown separately and is not real-project frequency.
- Frequency is the number of literal occurrences in tracked `*.java` and `*.kt`
  files for P and Q, including tests. "True" is read from source (`git grep` and
  reading), never from grafel. Graph counts come from a fresh `./grafel index`.
- Private repository names and paths are deliberately omitted.

## Counts

### Summary

| Area | Forms seen in P + Q | Occurrences in P + Q | Covered forms (occurrences) | Missing forms (occurrences) |
|---|---:|---:|---:|---:|
| Spring Security configuration | 0 | 0 | 0 | 0 |
| Method annotations | 4 | 28 | 2 (21) | 2 (7) |
| Filters | 0 | 0 | 0 | 0 |
| Auth managers | 0 | 0 | 0 | 0 |

Annotation rows with zero occurrence in P and Q are still counted in the form
table so the four requested areas have an explicit inventory. The only observed
missing forms are Jakarta `@PermitAll` and `@DenyAll` (7 occurrences in Q). No
observed form is linked wrongly: Q has 21 guard facts from 21 `@Secured` /
`@RolesAllowed` annotations, and 0 guard facts from its 7 `@PermitAll` /
`@DenyAll` annotations.

### Form table

`Coverage` names the support folder that covers the form, or `missing` when no
rule or link recognises its meaning. `Graph` is the result for P and Q.

| ID | Area | Form | P | Q | F | Current coverage | Graph |
|---|---|---|---:|---:|---:|---|---|
| C1 | Configuration | `@EnableWebSecurity` | 0 | 0 | 0 | missing; generic class annotation only | 0 |
| C2 | Configuration | `@EnableMethodSecurity` | 0 | 0 | 0 | missing; generic class annotation only | 0 |
| C3 | Configuration | `@EnableGlobalMethodSecurity` | 0 | 0 | 0 | missing; generic class annotation only | 0 |
| C4 | Configuration | `@Bean SecurityFilterChain` / `HttpSecurity` parameter | 0 | 0 | 0 | missing; only generic `@Bean` start hook in `support/jvm/spring/context/` | 0 |
| C5 | Configuration | `extends WebSecurityConfigurerAdapter` | 0 | 0 | 0 | missing; generic `EXTENDS outside ext` only | 0 |
| C6 | Configuration | `HttpSecurity` DSL (`authorizeHttpRequests`, `csrf`, `sessionManagement`) | 0 | 0 | 0 | missing | 0 |
| M1 | Method annotation | `@PreAuthorize` (method or class) | 0 | 0 | 3 | `support/jvm/spring/security/` (`rules.yaml`, method + class `inherit: methods`, emits `guard`) | F: 6 guard facts from 3 annotations plus class inheritance |
| M2 | Method annotation | `@PostAuthorize` | 0 | 0 | 0 | missing | 0 |
| M3 | Method annotation | `@PreFilter` | 0 | 0 | 0 | missing | 0 |
| M4 | Method annotation | `@PostFilter` | 0 | 0 | 0 | missing | 0 |
| M5 | Method annotation | `@Secured` (method or class) | 0 | 1 | 1 | `support/jvm/spring/security/` (`rules.yaml`, emits `guard`) | Q: 1 of 1 found, 0 missing, 0 wrong |
| M6 | Method annotation | `@RolesAllowed` (method or class; `jakarta.annotation.security` also matched) | 0 | 20 | 0 | `support/jvm/spring/security/` (`rules.yaml`, emits `guard`) | Q: 20 of 20 found, 0 missing, 0 wrong |
| M7 | Method annotation | `@PermitAll` | 0 | 6 | 0 | missing; package listed in `about.yaml` but no rule | Q: 0 found, 6 missing, 0 wrong |
| M8 | Method annotation | `@DenyAll` | 0 | 1 | 0 | missing; package listed in `about.yaml` but no rule | Q: 0 found, 1 missing, 0 wrong |
| M9 | Method annotation | `@AuthenticationPrincipal` (parameter annotation) | 0 | 0 | 0 | missing | 0 |
| F1 | Filter | `class ... extends OncePerRequestFilter` | 0 | 0 | 0 | missing meaning; generic `EXTENDS outside ext` only | 0 |
| F2 | Filter | `class ... extends GenericFilterBean` / `implements Filter` | 0 | 0 | 0 | missing meaning; generic `EXTENDS` / `IMPLEMENTS` only | Q: 1 test helper (`RenardeCookieFilter implements Filter`), not counted as Spring Security |
| F3 | Filter | `http.addFilterBefore/After/At(new X(), Y.class)` | 0 | 0 | 0 | missing | 0 |
| A1 | Auth manager | `@Bean AuthenticationManager authenticationManager(AuthenticationConfiguration)` | 0 | 0 | 0 | missing; only generic `@Bean` start hook in `support/jvm/spring/context/` | 0 |
| A2 | Auth manager | `@Bean AuthenticationProvider` / `DaoAuthenticationProvider` | 0 | 0 | 0 | missing; only generic `@Bean` start hook | 0 |
| A3 | Auth manager | `@Bean UserDetailsService` | 0 | 0 | 0 | missing; only generic `@Bean` start hook | 0 |
| A4 | Auth manager | `class ... implements UserDetailsService` with `loadUserByUsername` | 0 | 0 | 0 | missing meaning; generic `IMPLEMENTS outside ext` only | 0 |
| A5 | Auth manager | `AuthenticationManagerBuilder.userDetailsService/authenticationProvider` | 0 | 0 | 0 | missing | 0 |
| A6 | Auth manager | `@Bean PasswordEncoder` | 0 | 0 | 0 | missing; only generic `@Bean` start hook | 0 |

Context rows that are not Spring Security forms:
- `@Configuration` occurs 3 times in P (2 main, 1 test) and once in Q; none
  declares a `SecurityFilterChain`, `HttpSecurity`, filter or auth-manager bean.
  `support/jvm/spring/context/` covers the generic `@Bean` start hook and
  lifecycle hooks, not security configuration.
- `@Secured` is the only Spring Security annotation observed in P + Q: one method
  in Q's Spring security sample. `@RolesAllowed` (20), `@PermitAll` (6) and
  `@DenyAll` (1) in Q are `jakarta.annotation.security` forms; the same support
  folder covers `@RolesAllowed` by annotation name (its rules have no `from`,
  so a same-named annotation of any package matches).
- Q has non-Spring filter forms (`ContainerRequestFilter`, a Vert.x observer
  filter and a test servlet `Filter`) but no Spring Security filter, filter
  chain, auth manager or provider form.
- The fixture F covers method-level and class-level `@PreAuthorize` and
  method-level `@Secured`; it has no `@RolesAllowed`, config, filter or auth
  manager form. Its expected graph has 7 `guard` facts, including inheritance of
  the class-level `@PreAuthorize` to methods without their own guard.

### Current coverage by support folder

| Support folder | What it covers today | Limit |
|---|---|---|
| `support/jvm/spring/security/` | `rules.yaml` maps `@PreAuthorize`, `@Secured` and `@RolesAllowed` on methods and classes to `guard` facts. `about.yaml` names the pre-post, annotation and `jakarta.annotation.security` packages. `example/` proves method-level and class-level guards with inheritance. | No configuration, filter, auth-manager, `@PostAuthorize`, `@PreFilter`, `@PostFilter`, `@PermitAll`, `@DenyAll` or `@AuthenticationPrincipal` rule. |
| `support/jvm/spring/context/` | Generic `@Bean`, `@PostConstruct`, `@PreDestroy` and runner start/end facts; does not identify a security chain or provider. | No security meaning. |
| `support/jvm/spring/mvc/` | Controller routes and exception handlers; no security chain or filter registration. | No security meaning. |
| Java language linker | Generic `IMPORTS`, `EXTENDS` and `IMPLEMENTS` links to `outside ext:...`; a class can be seen as extending `OncePerRequestFilter` or implementing `UserDetailsService` only as an outside type. | No Spring-called lifecycle fact, filter order or provider wiring. |

### Proof of counts (commands)

`P` and `Q` are the public checkouts; paths are omitted. The same loop prints
every form row:

```sh
. tools/env.sh
P=/path/to/public-spring-sample
Q=/path/to/public-quarkus-quickstarts
F=support/jvm/spring/security/example
for pat in '@PreAuthorize' '@PostAuthorize' '@PreFilter' '@PostFilter' \
  '@Secured' '@RolesAllowed' '@PermitAll' '@DenyAll' \
  '@EnableWebSecurity' '@EnableMethodSecurity' '@EnableGlobalMethodSecurity' \
  'SecurityFilterChain' 'HttpSecurity' 'WebSecurityConfigurerAdapter' \
  'OncePerRequestFilter' 'GenericFilterBean' 'AuthenticationManager' \
  'AuthenticationProvider' 'AuthenticationManagerBuilder' 'UserDetailsService' \
  'DaoAuthenticationProvider' 'PasswordEncoder' 'addFilterBefore' \
  'addFilterAfter' 'authorizeHttpRequests' 'AuthenticationPrincipal'; do
  p=$(git -C "$P" grep -o -F "$pat" -- '*.java' '*.kt' 2>/dev/null | wc -l | tr -d ' ')
  q=$(git -C "$Q" grep -o -F "$pat" -- '*.java' '*.kt' 2>/dev/null | wc -l | tr -d ' ')
  f=$(grep -ro -F "$pat" "$F" --include='*.java' 2>/dev/null | wc -l | tr -d ' ')
  printf '%-32s P=%s Q=%s F=%s\n' "$pat" "$p" "$q" "$f"
done
T=$(mktemp -d)
GRAFEL_METRICS=0 ./grafel index "$P" "$T/p"
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/q"
sqlite3 "$T/p/graph.db" "select count(*) from fact where key='guard';"  # 0
sqlite3 "$T/q/graph.db" "select count(*) from fact where key='guard';"  # 21
sqlite3 "$T/q/graph.db" "select value,count(*) from fact where key='guard' group by value order by count(*) desc;"
```

Q guard values (21 facts): `admin` 9, `user` 7, `standardRole` 1, `adminRole` 1,
`User, Admin` 1, `READER, WRITER` 1, `Admin` 1. The one `@Secured("admin")` is
the `admin` fact on `GreetingController.hello`.

## Ranked gaps

Ranking: observed frequency in the two public projects first, then the smallest
bounded change from the existing rule form. The zero-frequency rows are known
Spring Security forms recorded in released grafel checks, but
`docs/plan/technologies.md` still requires a real repository using a form before
its implementation is opened; treat those rows as validation-first candidates.

| Rank | Gap | Frequency P + Q | Missing today | Bounded candidate | Support / code folders |
|---:|---|---:|---|---|---|
| 1 | `@PermitAll` / `@DenyAll` guards | 7 (6 + 1) in Q, 0 in P | 7 guard facts (all 7 annotations) | Add method and class rules with `inherit: methods` and `from: [jakarta.annotation.security]`, emitting `guard = permit all` / `guard = deny all`; extend the existing fixture. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/example/` (no shared code) |
| 2 | `@PostAuthorize`, `@PreFilter`, `@PostFilter` | 0 in P + Q | 0 facts observed; forms absent | Add method and class annotation rules emitting `guard` with the expression argument, mirroring `@PreAuthorize`. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/example/` |
| 3 | `@EnableWebSecurity`, `@EnableMethodSecurity`, `@EnableGlobalMethodSecurity` | 0 in P + Q | 0 facts observed; forms absent | Add class annotation rules emitting `security config = <AnnotationName>` (one fact per class); no chain inference yet. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/example/` |
| 4 | `SecurityFilterChain` carrier and `HttpSecurity` DSL | 0 in P + Q | 0 facts observed; forms absent | Recognise `@Configuration` class with `@Bean SecurityFilterChain <name>(HttpSecurity)` and legacy `extends WebSecurityConfigurerAdapter`; emit a `security chain` fact on the class/method and `chain call` facts for direct `authorizeHttpRequests` / `csrf` / `sessionManagement` calls. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/example/`, plus the narrow Java method-return/parameter-type condition if the rule form cannot see it (`src/languages/java/nodes/link_nodes_calls.blood`) |
| 5 | `OncePerRequestFilter` / `GenericFilterBean` and `addFilterBefore/After/At` | 0 in P + Q | 0 facts observed; forms absent | Class rule for `extends OncePerRequestFilter` / `GenericFilterBean` emits `filter = <base>`; call rule on `HttpSecurity` emits `filter before/after/at = <new filter>, <relative filter>`. Depends on rank 4's carrier. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/library.yaml` (if `HttpSecurity` receiver typing is needed), `support/jvm/spring/security/example/` |
| 6 | Auth-manager and provider beans | 0 in P + Q | 0 facts observed; forms absent | Recognise `@Bean AuthenticationManager`, `AuthenticationProvider`, `DaoAuthenticationProvider`, `UserDetailsService`, `PasswordEncoder` and `implements UserDetailsService` with `loadUserByUsername`; emit `security provider = <type/interface>` on the provider method or class. Add legacy `AuthenticationManagerBuilder` calls only if the same rule stays small. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/example/`, same narrow type condition as rank 4 if needed (`src/languages/java/nodes/link_nodes_calls.blood`) |
| 7 | `@AuthenticationPrincipal` parameter annotation | 0 in P + Q | 0 facts observed; form absent | Add a bounded parameter-annotation emit for a method parameter annotated `@AuthenticationPrincipal`, giving `principal = <parameterType>` on the method; unknown or unannotated parameter gives nothing. | `support/jvm/spring/security/rules.yaml`, `support/jvm/spring/security/example/`; a new parameter-annotation word in `src/core/rules.blood` only if no existing rule form can name a parameter |

### Proof sketches for the ranked candidates

1. **`@PermitAll` / `@DenyAll` guards.** Input: `@PermitAll public String hello()`
   and `@DenyAll public String denied()` inside a resource, plus a class-level
   `@PermitAll` with one unannotated method. Output: `fact hello guard = permit
   all`, `fact denied guard = deny all`, and one inherited class-level guard
   fact for the unannotated method. Edge cases: no-argument annotations; a
   method with its own guard keeps that guard; a same-named annotation from an
   unrelated package and an unannotated method must not emit a guard. Files:
   `support/jvm/spring/security/rules.yaml` and its `example/`; proof is a new
   expected graph line in the support fixture and no change to P or Q that
   lacks these annotations.

2. **Remaining method annotations.** Input: `@PostAuthorize("returnObject.owner ==
   authentication.name")`, `@PreFilter("filterObject.owner == authentication.name")`,
   `@PostFilter("filterObject.owner == authentication.name")` on methods, and a
   class-level `@PostAuthorize`. Output: matching `guard = <expression>` facts
   with class inheritance. Edge cases: annotation with an empty/missing value
   gives no guessed guard; unrelated same-named annotation gives none; an
   existing `@PreAuthorize` guard is unchanged.

3. **Configuration annotations.** Input: `@Configuration @EnableWebSecurity class
   SecurityConfig`, `@EnableMethodSecurity(prePostEnabled = true)` on another
   class, `@EnableGlobalMethodSecurity(prePostEnabled = true)` on a third.
   Output: one `security config = EnableWebSecurity` / `EnableMethodSecurity` /
   `EnableGlobalMethodSecurity` fact on the annotated class. Edge cases: plain
   `@Configuration` gives no security-config fact; `@ConfigurationProperties`
   must not match `@Configuration`; annotation arguments do not change the
   fact name; a method annotation is not a class fact.

4. **`SecurityFilterChain` carrier and DSL.** Input: `@Configuration @EnableWebSecurity
   class SecurityConfig { @Bean SecurityFilterChain filterChain(HttpSecurity http)
   { http.csrf(c -> c.disable()).authorizeHttpRequests(a -> a.requestMatchers("/public/**")
   .permitAll().anyRequest().authenticated()); return http.build(); } }` and
   legacy `class LegacyConfig extends WebSecurityConfigurerAdapter { protected
   void configure(HttpSecurity http) { ... } }`. Output: `fact SecurityConfig
   security chain = SecurityFilterChain` plus `chain call = csrf` and `chain call
   = authorizeHttpRequests` on `filterChain`, and a legacy chain fact on
   `LegacyConfig.configure`. Edge cases: `@Bean DataSource dataSource()` gives
   no chain; a method returning `Object` named `filterChain` gives none; a
   non-`HttpSecurity` receiver call gives no chain call; `@Configuration` alone
   gives no chain.

5. **Filters and relative registration.** Input: `class JwtAuthFilter extends
   OncePerRequestFilter { protected void doFilterInternal(...) { ... } }` and
   `http.addFilterBefore(new JwtAuthFilter(), UsernamePasswordAuthenticationFilter.class).addFilterAfter(new
   AuditFilter(), JwtAuthFilter.class)`. Output: `fact JwtAuthFilter filter =
   OncePerRequestFilter`, `fact AuditFilter filter = GenericFilterBean` when that
   base is used, and `fact SecurityConfig.filterChain filter before = JwtAuthFilter,
   UsernamePasswordAuthenticationFilter` / `filter after = AuditFilter,
   JwtAuthFilter`. Edge cases: a plain class named `JwtAuthFilter` with no known
   base gives no filter fact; a filter argument that is not a known `new X()` or
   variable type gives no class link; an unknown relative class keeps no guessed
   order; `addFilterBefore` and `addFilterAfter` remain distinct; a non-Spring
   JAX-RS `ContainerRequestFilter` gives none.

6. **Auth-manager and provider beans.** Input: `@Configuration class SecurityConfig
   { @Bean AuthenticationManager authenticationManager(AuthenticationConfiguration c)
   { ... } @Bean AuthenticationProvider authenticationProvider() { ... } @Bean
   UserDetailsService userDetailsService() { return new CustomUserDetailsService(); }
   @Bean PasswordEncoder passwordEncoder() { ... } }` and `class
   CustomUserDetailsService implements UserDetailsService { public UserDetails
   loadUserByUsername(String name) { ... } }`. Output: `security provider =
   AuthenticationManager` / `AuthenticationProvider` / `UserDetailsService` /
   `PasswordEncoder` on each bean method, and `security provider = UserDetailsService`
   on `CustomUserDetailsService`; an implementation call to
   `loadUserByUsername` keeps its normal call link. Edge cases: a non-`@Bean`
   method returning `UserDetailsService` gives no provider fact; the
   `UserDetailsService` interface declaration itself gives none; a class that
   does not implement the interface or lacks `loadUserByUsername` gives none;
   unknown return/parameter types stay open; legacy `AuthenticationManagerBuilder`
   is optional and must not turn arbitrary `builder` calls into providers.

7. **`@AuthenticationPrincipal` parameter.** Input: `public String me(@AuthenticationPrincipal
   UserDetails user) { ... }` and a class method with a plain `UserDetails user`
   parameter. Output: `fact me principal = UserDetails` for the annotated
   parameter only. Edge cases: unannotated parameter gives nothing; unknown
   parameter type gives no guess; annotation on a field/local is not a method
   parameter fact; another package's same-named annotation gives nothing.

The two zero-frequency observations above are explicit limits of the available
public corpus: no Spring Security configuration, filter or auth-manager code is
present in P or Q. A future implementation task for ranks 3–7 needs a public
repository that really uses the form, its source read, and its new/gone links
checked before merge; ranks 1–2 can be implemented and proven from the existing
support fixture, with rank 1 additionally proven against Q's 7 missing guards.
