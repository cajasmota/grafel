# Check on real projects: Spring fields, validation, access and wiring

Checked 2026-12-31 against `spring-petclinic` and `spring-realworld` in
`~/Developer/grafel-work/corpora/`. "True" is read from source (`grep` and reading the
named lines), never from grafel. "In the graph" is read from the present index of each
project (`./grafel index`, graph.db in `$T`). Main source is counted unless a test count
is named. The old claims are from `old-grafel/docs/coverage/detail/lang.java.framework.spring-boot.md`
(`dto_extraction`, `request_shape`, `response_shape`, `request_validation`, `auth_coverage`,
`middleware`, `di_binding`, `di_injection_point`, the transaction rules in one row, and
`error_flow`).

Counting rules:
- A request DTO edge is a handler parameter bound as a command/form object: `@RequestBody`,
  `@ModelAttribute`, or a bare command object, plus a response DTO return type.
- A request/response shape is the declared fields of the DTO classes those handlers bind or
  return (own fields; inherited form fields are named in the answers below).
- A validation site is a handler-parameter `@Valid`, a Bean Validation constraint on a DTO
  field, or a `BindingResult` handler parameter.
- An authorization site is a method/class security annotation or one global `HttpSecurity`
  matcher clause (`.antMatchers(...).permitAll()` / `.authenticated()` / `.anyRequest()`).
- A middleware site is a filter/interceptor class or a registration call.
- A DI binding is a `@Bean` factory method; an injection point is one constructor parameter,
  Lombok `@AllArgsConstructor` bean field, or `@Autowired`/`@Inject` field.
- An error-flow event is one `throw new`, typed `catch`, or `throws` clause.
- Abilities with fewer than five source occurrences are marked so and get no proposal.

## Table at the top

| Ability (old status) | In the source | In the graph | Verdict |
|---|---:|---:|---|
| `dto_extraction` (full) | 17 DTO edges: 16 request DTO bindings (10 petclinic command objects, 6 realworld `@RequestBody`) + 1 response DTO (`Vets`; the count looks for names with Dto, Response or Vets, so the `*Data` classes that realworld returns in maps are not in it) | 0 endpoint-to-DTO links (36 endpoints have only incoming `IMPLEMENTS`) | **missing** |
| `request_shape` (full) | 27 fields of request DTO classes (9 petclinic, 18 realworld) | 0 endpoint request shapes; 27 raw `field` rows exist on class nodes | **missing** |
| `response_shape` (full) | 33 fields of response DTO classes (1 petclinic `Vets`, 32 realworld data DTOs) | 0 endpoint response shapes; 33 raw `field` rows exist | **missing** |
| `request_validation` (partial) | 42 sites: 11 handler `@Valid`, 25 field constraints, 6 `BindingResult` params | 0 validation facts/links; 0 parameter or field annotations | **missing** |
| `auth_coverage` (full) | 7 global `HttpSecurity` clauses (realworld) + 0 security annotations | 0 `guard` facts on endpoints; 0 auth links | **missing** |
| `middleware` (partial) | 3 sites: 1 `OncePerRequestFilter` class, 1 interceptor registration, 1 filter registration | 0 middleware facts/links; 0 middleware chains | **missing** (below five: no proposal) |
| `di_binding` (full) | 5 `@Bean` methods (1 petclinic, 4 realworld); 0 `@Scope` | 0 binding links; 5 `@Bean` start facts; 5 `IMPLEMENTS` to injected interfaces (7 project type `IMPLEMENTS` total) | **missing** |
| `di_injection_point` (full) | 49 injection points: petclinic 6 explicit ctor params; realworld 31 Lombok fields + 6 explicit ctor params + 6 `@Autowired` fields | 0 `INJECTED_INTO` facts/links; no injection link kind | **missing** |
| transaction rules (full) | 3 main `@Transactional` (2 petclinic `readOnly=true`, 1 realworld default) + 7 test `@Transactional` in petclinic | 3 main + 7 test `transaction` facts; `readOnly` and default propagation captured | **same** (observed forms; below five main: no proposal) |
| `error_flow` (full) | 34 events: 18 `throw new`, 5 `catch`, 11 `throws` clauses | 0 `THROWS`/`CATCHES` links or exception nodes; 3 `@ExceptionHandler` facts found | **missing** |

## Answers to the questions

**Which fields does `POST /owners/new` take, and which are checked how?**
Source: `OwnerController.java:77-87` binds `@Valid Owner owner` with `BindingResult` and
`@InitBinder setAllowedFields("firstName", "lastName", "address", "city", "telephone")`
(`OwnerController.java:59-62`). The form fields are `firstName`, `lastName` (inherited from
`Person.java:32-39`), `address`, `city`, `telephone` (`Owner.java:55-65`); `pets` is in
`Owner` (`Owner.java:70`) but excluded by the allowed-fields list, and `id` is inherited
from `BaseEntity.java:37`. Checks: `@NotBlank` on `firstName`, `lastName`, `address`,
`city`, `telephone`; `@Size(max=30)` on `firstName`, `lastName`; `@Size(max=255)` on
`address`; `@Size(max=80)` on `city`; `@Pattern(regexp="\\d{10}")` on `telephone`
(`Owner.java:53-64`, `Person.java:32-38`); binding errors are read from `BindingResult`.
Graph: `POST /owners/new` exists and `IMPLEMENTS processCreationForm`, whose node carries
only the parameter types `Owner;BindingResult;RedirectAttributes`; the 7 `field` rows
(including `pets` and `id` from the class chain) can be found by manual joins, but there
is no validation annotation, `@Valid`, `@InitBinder` or allowed-fields entry in graph.db.

**Who may call `POST /users` (realworld) and `POST /owners/new` (petclinic)?**
Source: realworld `POST /users` is public through
`.antMatchers(HttpMethod.POST, "/users", "/users/login").permitAll()`
(`WebSecurityConfig.java:57-58`); `GET /articles/feed` requires authentication
(`WebSecurityConfig.java:55-56`), and everything else falls to `.anyRequest().authenticated()`
(`WebSecurityConfig.java:61-62`). `JwtTokenFilter.java:19-47` reads the bearer token and
sets the security context. Petclinic has no Spring Security dependency or guard, so all 17
endpoints are open. Graph: both projects have 0 `guard` facts on any endpoint; it cannot
answer who may call any endpoint.

**Which class is behind an interface that is injected?**
Source: realworld `UserRepository` (injected in `UserService.java:26,72`,
`JwtTokenFilter.java:20`, validators) is implemented by `MyBatisUserRepository.java:12`;
likewise `ArticleRepository` -> `MyBatisArticleRepository.java:12`, `CommentRepository` ->
`MyBatisCommentRepository.java:11`, `ArticleFavoriteRepository` ->
`MyBatisArticleFavoriteRepository.java:11`, `JwtService` -> `DefaultJwtService.java:18`.
Petclinic injects `OwnerRepository`, `PetTypeRepository`, `VetRepository` and has no
implementation class in the project (Spring Data interfaces). Graph: realworld has the 5
`IMPLEMENTS` links for the injected interfaces (plus 2 for `Node`), so this answer is
available at type level; petclinic has 0 project `IMPLEMENTS` links, correctly no class in
source. The injection edges themselves are absent.

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1281
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/spring-petclinic $T/petclinic
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/spring-realworld $T/realworld
P=~/Developer/grafel-work/corpora/spring-petclinic
R=~/Developer/grafel-work/corpora/spring-realworld

# endpoints in graph (and source mapping annotations by reading)
sqlite3 $T/petclinic/graph.db "select count(*) from node where kind=7;"   # 17
sqlite3 $T/realworld/graph.db "select count(*) from node where kind=7;"   # 19
grep -rnE '@(GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\b' --include='*.java' $P/src/main/java | wc -l  # 18 (17 methods + 1 class prefix)
grep -rnE '@(GetMapping|PostMapping|PutMapping|DeleteMapping|PatchMapping|RequestMapping)\b' --include='*.java' $R/src/main/java | wc -l  # 26 (19 methods + 7 class prefixes)

# DTO extraction: request bindings
grep -rnE '@Valid\b' --include='*.java' $P/src/main/java | wc -l   # 5 validated command objects
grep -rnE '@ModelAttribute[[:space:]]+[A-Z]' --include='*.java' $P/src/main/java | wc -l  # 1 handler param
grep -rnE '^\s*public .*\(' --include='*.java' $P/src/main/java/org/springframework/samples/petclinic/owner/{OwnerController,PetController,VisitController}.java | grep -oE '[(,][[:space:]]*(Owner|Pet|Visit)[[:space:]]+[a-z][A-Za-z0-9_]*' | wc -l  # 4 bare command objects
grep -rnE '@RequestBody\b' --include='*.java' $R/src/main/java | wc -l  # 6
grep -rnE 'public (@ResponseBody )?(Vets|[A-Z][A-Za-z0-9_]*Dto|[A-Z][A-Za-z0-9_]*DTO|[A-Z][A-Za-z0-9_]*Response)\b' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 1 (VetController.java:73 Vets)
sqlite3 $T/petclinic/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where s.kind=7 and d.kind=3;"  # 0 endpoint->type links
sqlite3 $T/realworld/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where s.kind=7 and d.kind=3;" # 0

# request shape: declared fields of DTO classes
grep -hE 'private .*;' $P/src/main/java/org/springframework/samples/petclinic/owner/{Owner,Pet,Visit}.java | wc -l  # 9 (4+3+2)
grep -hE 'private .*;' $R/src/main/java/io/spring/application/user/{RegisterParam,UpdateUserParam}.java $R/src/main/java/io/spring/application/article/{NewArticleParam,UpdateArticleParam}.java | wc -l  # 15
sed -n '96,102p' $R/src/main/java/io/spring/api/CommentsApi.java | grep -cE 'private .*;'  # 1
sed -n '69,79p' $R/src/main/java/io/spring/api/UsersApi.java | grep -cE 'private .*;'  # 2
sqlite3 $T/petclinic/graph.db "select count(*) from field f join node o on o.id=f.owner where o.name in ('Owner','Pet','Visit');"  # 9 raw field rows
sqlite3 $T/realworld/graph.db "select count(*) from field f join node o on o.id=f.owner where o.name in ('NewArticleParam','UpdateArticleParam','NewCommentParam','RegisterParam','LoginParam','UpdateUserParam');"  # 18 raw field rows
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key in ('request-shape','shape','bindings');"  # 0

# response shape: declared fields of response DTO classes
grep -hE 'private .*;' $P/src/main/java/org/springframework/samples/petclinic/vet/Vets.java $R/src/main/java/io/spring/application/data/{ArticleData,CommentData,ProfileData,UserData,UserWithToken}.java | wc -l  # 33 (1+11+6+5+5+5)
sqlite3 $T/petclinic/graph.db "select count(*) from field f join node o on o.id=f.owner where o.name='Vets';"  # 1 raw field row
sqlite3 $T/realworld/graph.db "select count(*) from field f join node o on o.id=f.owner where o.name in ('ArticleData','CommentData','ProfileData','UserData','UserWithToken');"  # 32 raw field rows
sqlite3 $T/realworld/graph.db "select count(*) from fact where key in ('response-shape','shape');"  # 0

# request validation
grep -rnE '@Valid\b' --include='*.java' $P/src/main/java | wc -l  # 5 handler params (all @Valid in petclinic main)
grep -rnE '@Valid\b' --include='*.java' $R/src/main/java | grep -E 'Controller|Api\.java' | wc -l  # 6 handler params (4 more are service params)
grep -rnE '@(NotNull|NotBlank|NotEmpty|Size|Pattern|Email|Min|Max|Positive|PositiveOrZero|Negative|NegativeOrZero|DecimalMin|DecimalMax|Digits|Past|Future|AssertTrue|AssertFalse)\b' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 25 field constraints (13+12)
grep -rnE '\bBindingResult [a-zA-Z]' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 6 (all petclinic)
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key in ('valid','validation','binding');"  # 0
sqlite3 $T/realworld/graph.db "select count(*) from fact where key in ('valid','validation','binding');"  # 0

# auth coverage
grep -nE '^\s*\.(antMatchers|requestMatchers|anyRequest)' $R/src/main/java/io/spring/api/security/WebSecurityConfig.java | wc -l  # 7 clauses (all realworld)
grep -rnE '@(PreAuthorize|PostAuthorize|Secured|RolesAllowed|PermitAll|DenyAll)\b' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 0 annotations
grep -rnE '@AuthenticationPrincipal\b' --include='*.java' $R/src/main/java | wc -l  # 16 principal params (not a guard rule)
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key='guard';"  # 0
sqlite3 $T/realworld/graph.db "select count(*) from fact where key='guard';"  # 0

# middleware
grep -rnE 'extends OncePerRequestFilter|implements HandlerInterceptor|implements WebFilter' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 1 (JwtTokenFilter.java:19)
grep -rnE '\.addInterceptor\(|http\.addFilterBefore\(|addFilter\(' --include='*.java' $P/src/main/java $R/src/main/java | grep -vE ':[0-9]+:[[:space:]]*(//|\*)' | wc -l  # 2 (WebConfiguration.java:59, WebSecurityConfig.java:64)
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key in ('middleware','middleware-chain','filters','interceptor');"  # 0
sqlite3 $T/realworld/graph.db "select count(*) from fact where key in ('middleware','middleware-chain','filters','interceptor');"  # 0

# DI binding
grep -rnE '@Bean\b' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 5 (1 petclinic, 4 realworld)
grep -rnE '@(Scope|RequestScope|SessionScope|ApplicationScope)\b' --include='*.java' $P/src/main/java $R/src/main/java | wc -l  # 0
sqlite3 $T/petclinic/graph.db "select count(*) from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where f.key='called by' and f.value like 'Spring, at the start' and fi.path like 'src/main/%';"  # 1 @Bean start fact
sqlite3 $T/realworld/graph.db "select count(*) from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where f.key='called by' and f.value like 'Spring, at the start' and fi.path like 'src/main/%';"  # 4 @Bean start facts
sqlite3 $T/realworld/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=4 and s.kind=3 and d.kind=3 and d.name in ('UserRepository','ArticleRepository','CommentRepository','ArticleFavoriteRepository','JwtService','OwnerRepository','PetTypeRepository','PetRepository','VetRepository');"  # 5 injected interface IMPLEMENTS
sqlite3 $T/realworld/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=4 and s.kind=3 and d.kind=3;"  # 7 project type IMPLEMENTS
sqlite3 $T/petclinic/graph.db "select count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where l.kind=4 and s.kind=3 and d.kind=3;"  # 0

# DI injection points
grep -nE 'public (OwnerController|PetController|VisitController|VetController|PetTypeFormatter)\(' $P/src/main/java/org/springframework/samples/petclinic/owner/*.java $P/src/main/java/org/springframework/samples/petclinic/vet/*.java  # 5 ctors, 6 params by reading (PetController has 2)
grep -rnE '^\s*@AllArgsConstructor\b' --include='*.java' $R/src/main/java | wc -l  # 33 classes; 14 are stereotype beans with 31 injected fields by reading
grep -rnE '@Autowired private' --include='*.java' $R/src/main/java | wc -l  # 6 fields
grep -nE 'public (UserService|MyBatis[A-Za-z]+Repository)\(' $R/src/main/java/io/spring/application/user/UserService.java $R/src/main/java/io/spring/infrastructure/repository/*.java  # 5 ctors, 6 non-primitive params by reading (UserService 2, 4 MyBatis 1 each)
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key in ('inject','injected','injection','autowired');"  # 0
sqlite3 $T/realworld/graph.db "select count(*) from fact where key in ('inject','injected','injection','autowired');"  # 0

# transaction rules
grep -rnE '@Transactional\b' --include='*.java' $P/src/main/java | wc -l  # 2 main (both readOnly=true)
grep -rnE '@Transactional\b' --include='*.java' $R/src/main/java | wc -l  # 1 main (default)
grep -rnE '@Transactional\b' --include='*.java' $P/src/test/java | wc -l  # 7 tests
grep -rnE '@Transactional\b' --include='*.java' $R/src/test/java 2>/dev/null | wc -l  # 0
sqlite3 $T/petclinic/graph.db "select count(*) from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where f.key='transaction' and fi.path like 'src/main/%';"  # 2
sqlite3 $T/realworld/graph.db "select count(*) from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where f.key='transaction' and fi.path like 'src/main/%';"  # 1
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key='transaction';"  # 9 (2 main + 7 tests)
sqlite3 $T/realworld/graph.db "select count(*) from fact where key='transaction';"  # 1
sqlite3 $T/petclinic/graph.db "select n.name, n.line, f.value from fact f join node n on n.id=f.subject where f.key='transaction' and n.line in (44,54);"  # findAll|44|required, read only ; findAll|54|required, read only
sqlite3 $T/realworld/graph.db "select n.name, n.line, f.value from fact f join node n on n.id=f.subject where f.key='transaction';"  # save|19|required

# error flow
grep -rnE '\bthrow new\b' --include='*.java' $P/src/main/java | wc -l  # 3
grep -rnE '\bthrow new\b' --include='*.java' $R/src/main/java | wc -l  # 15
grep -rnE '\bcatch\s*\(' --include='*.java' $P/src/main/java | wc -l  # 2
grep -rnE '\bcatch\s*\(' --include='*.java' $R/src/main/java | wc -l  # 3
grep -rnE '\bthrows\b' --include='*.java' $P/src/main/java | grep -vE ':[[:space:]]*\*' | wc -l  # 3
grep -rnE '\bthrows\b' --include='*.java' $R/src/main/java | grep -vE ':[[:space:]]*\*' | wc -l  # 8
grep -rnE '@ExceptionHandler\b' --include='*.java' $R/src/main/java | wc -l  # 3 (0 petclinic)
grep -rnE '@ResponseStatus\b' --include='*.java' $R/src/main/java | wc -l  # 3 (0 petclinic)
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key like '%throw%' or key like '%catch%';"  # 0
sqlite3 $T/realworld/graph.db "select count(*) from fact where key like '%throw%' or key like '%catch%';"  # 0
sqlite3 $T/realworld/graph.db "select count(*) from fact where key='called by' and value like 'Spring, for errors%';"  # 3 exception-handler facts
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key='called by' and value like 'Spring, for errors%';"  # 0
```

Counted by hand from the listed signatures; no command gives these numbers, so take them as approximate: in petclinic the 7
mapped controller methods contain 10 command-object parameters (5 `@Valid`, 1
`@ModelAttribute`, 4 bare); realworld has 6 `@RequestBody` parameters; petclinic has 6
explicit constructor injection parameters; realworld has 31 Lombok-injected bean fields,
6 non-primitive explicit constructor parameters, and 6 `@Autowired` fields. The random
samples below use `random.seed(1281)` over the occurrence list for each ability (all
occurrences when fewer than ten).

## Sampled places (ten at random, file and line of each miss)

All sampled places are misses except the three transaction places, which hit the graph.

- `dto_extraction` (10 of 17): `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/PetController.java:145`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/PetController.java:108` (`@Valid Pet`), `spring-realworld/src/main/java/io/spring/api/CommentsApi.java:44`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/vet/VetController.java:73` (response `Vets`), `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:155`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/PetController.java:101`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/PetController.java:108` (`Owner`), `spring-realworld/src/main/java/io/spring/api/CurrentUserApi.java:44`, `spring-realworld/src/main/java/io/spring/api/ArticlesApi.java:30`, `spring-realworld/src/main/java/io/spring/api/ArticleApi.java:48`.
- `request_shape` (10 of 27): `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Pet.java:59`, `spring-realworld/src/main/java/io/spring/application/user/UpdateUserParam.java:19`, `spring-realworld/src/main/java/io/spring/api/UsersApi.java:75`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Owner.java:70`, `spring-realworld/src/main/java/io/spring/application/article/NewArticleParam.java:27`, `spring-realworld/src/main/java/io/spring/application/article/NewArticleParam.java:19`, `spring-realworld/src/main/java/io/spring/application/article/NewArticleParam.java:22`, `spring-realworld/src/main/java/io/spring/application/article/UpdateArticleParam.java:13`, `spring-realworld/src/main/java/io/spring/application/user/RegisterParam.java:25`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Visit.java:41`.
- `response_shape` (10 of 33): `spring-realworld/src/main/java/io/spring/application/data/CommentData.java:18`, `spring-realworld/src/main/java/io/spring/application/data/ArticleData.java:24`, `spring-realworld/src/main/java/io/spring/application/data/UserWithToken.java:9`, `spring-realworld/src/main/java/io/spring/application/data/ProfileData.java:15`, `spring-realworld/src/main/java/io/spring/application/data/CommentData.java:19`, `spring-realworld/src/main/java/io/spring/application/data/ArticleData.java:19`, `spring-realworld/src/main/java/io/spring/application/data/ArticleData.java:21`, `spring-realworld/src/main/java/io/spring/application/data/ArticleData.java:23`, `spring-realworld/src/main/java/io/spring/application/data/UserData.java:11`, `spring-realworld/src/main/java/io/spring/application/data/ProfileData.java:14`.
- `request_validation` (10 of 42): `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Visit.java:43`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/PetController.java:145` (`BindingResult`), `spring-realworld/src/main/java/io/spring/application/user/RegisterParam.java:15`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/model/Person.java:37`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Owner.java:58`, `spring-realworld/src/main/java/io/spring/application/user/RegisterParam.java:20`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:155`, `spring-realworld/src/main/java/io/spring/api/UsersApi.java:40` (`@Valid`), `spring-realworld/src/main/java/io/spring/application/article/NewArticleParam.java:21`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/model/Person.java:33`.
- `auth_coverage` (all 7): `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:49`, `:51`, `:53`, `:55`, `:57`, `:59`, `:61`.
- `middleware` (all 3): `spring-realworld/src/main/java/io/spring/api/security/JwtTokenFilter.java:19`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:59`, `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:64`.
- `di_binding` (all 5): `spring-petclinic/src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:47`, `spring-realworld/src/main/java/io/spring/JacksonCustomizations.java:17`, `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:25`, `:30`, `:67`.
- `di_injection_point` (10 of 49): `spring-realworld/src/main/java/io/spring/application/ArticleQueryService.java:28`, `spring-realworld/src/main/java/io/spring/api/ProfileApi.java:26`, `spring-realworld/src/main/java/io/spring/api/ArticleFavoriteApi.java:26`, `spring-realworld/src/main/java/io/spring/api/CurrentUserApi.java:28`, `spring-realworld/src/main/java/io/spring/application/CommentQueryService.java:20`, `spring-realworld/src/main/java/io/spring/api/CurrentUserApi.java:29`, `spring-realworld/src/main/java/io/spring/api/UsersApi.java:35`, `spring-realworld/src/main/java/io/spring/api/ArticlesApi.java:25`, `spring-realworld/src/main/java/io/spring/api/TagsApi.java:15`, `spring-realworld/src/main/java/io/spring/api/ArticleFavoriteApi.java:25`.
- `error_flow` (10 of 34): `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:36`, `spring-realworld/src/main/java/io/spring/api/exception/ErrorResourceSerializer.java:16`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:46`, `spring-realworld/src/main/java/io/spring/infrastructure/mybatis/DateTimeHandler.java:22`, `spring-realworld/src/main/java/io/spring/infrastructure/service/DefaultJwtService.java:46`, `spring-realworld/src/main/java/io/spring/graphql/UserMutation.java:65`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:72`, `spring-realworld/src/main/java/io/spring/graphql/ArticleMutation.java:109`, `spring-realworld/src/main/java/io/spring/graphql/ArticleDatafetcher.java:50`, `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java:59`.
- transaction rules (all 3 main, hits): `spring-petclinic/src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:44`, `:54`, `spring-realworld/src/main/java/io/spring/infrastructure/repository/MyBatisArticleRepository.java:20`.

## Ranked gaps (most frequent first)

1. **DI injection points (49 occurrences, 0 found).** Examples:
   `spring-realworld/src/main/java/io/spring/api/UsersApi.java:33-37` (five Lombok
   `@AllArgsConstructor` controller fields, no injection link) and
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:55`
   (constructor `OwnerRepository` parameter, no link). Proposal: add a Java DI rule/reader
   that emits one injection fact or link `(provider type -> consumer type, via constructor /
   field, qualifier, line)` for stereotype beans, including Lombok
   `@AllArgsConstructor` fields and `@Autowired`/`@Inject` fields.
2. **Request validation (42 occurrences, 0 found).** Examples:
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Owner.java:53-64` (`@NotBlank`, `@Size`, `@Pattern` on
   fields) and `spring-realworld/src/main/java/io/spring/api/UsersApi.java:73-78` (`@NotBlank`, `@Email` on
   `LoginParam` fields), none present in graph.db. Proposal: record parameter annotations
   and DTO field constraint facts (name, type, annotation literal arguments, valid flag,
   `BindingResult` binding) on the Java function/field nodes.
3. **Error flow (34 occurrences, 0 found).** Examples:
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/system/CrashController.java:33` (`throw new RuntimeException`) and
   `spring-realworld/src/main/java/io/spring/api/ArticleApi.java:54` (`throw new NoAuthorizationException`),
   with no exception node or edge. Proposal: emit `THROWS`/`CATCHES` links from a Java
   method to shared exception nodes for `throw new X`, typed `catch (X|Y)`, and the `throws`
   clause, and attach `@ExceptionHandler` to the exception type it handles.
4. **Response shape (33 declared fields, 0 endpoint shapes).** Examples:
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/vet/Vets.java:33` (`vets`) and
   `spring-realworld/src/main/java/io/spring/application/data/ArticleData.java:15-27` (11 fields, returned in
   response maps), only raw `field` rows exist. Proposal: link each endpoint to its
   response DTO type(s) and expose the reachable field names/types as the response shape.
5. **Request shape (27 declared fields, 0 endpoint shapes).** Examples:
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/Owner.java:55-70` and
   `spring-realworld/src/main/java/io/spring/application/user/RegisterParam.java:18-25`, only raw `field` rows
   exist without a binding link from the handler. Proposal: attach each bound command/form
   DTO (including inherited fields and `@InitBinder` allowed fields) to the endpoint
   request shape.
6. **DTO extraction (17 edges, 0 found).** Examples:
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:78` (`@Valid Owner` command object) and
   `spring-realworld/src/main/java/io/spring/api/ArticlesApi.java:30` (`@Valid @RequestBody NewArticleParam`),
   with no endpoint-to-DTO link. Proposal: emit `ACCEPTS_INPUT`/`RETURNS` links from the
   endpoint node to project DTO type nodes for `@RequestBody`, `@ModelAttribute`, bare
   command objects, and unwrapped return types.
7. **Auth coverage (7 global clauses, 0 found).** Examples:
   `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:57` (public `POST /users`,
   `/users/login`) and `:61` (`anyRequest().authenticated()`); the 19 realworld endpoints
   have 0 guard facts. Proposal: parse `HttpSecurity` matcher clauses and security
   annotations into a guard fact on each endpoint, with method > class > global precedence
   and unknown for dynamic expressions.
8. **DI binding (5 `@Bean` methods, 0 binding links).** Examples:
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:47` (`@Bean LocaleResolver
   localeResolver`) and `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:30`
   (`@Bean PasswordEncoder passwordEncoder`), both only have a `Spring, at the start` fact.
   Proposal: emit a binding link from the bean return type (or explicit bean name) to the
   `@Bean` method, with scope when present, and connect injected interfaces to their
   project implementation class.
9. **Middleware (3 occurrences, below five: no proposal).** All three:
   `spring-realworld/src/main/java/io/spring/api/security/JwtTokenFilter.java:19`,
   `spring-petclinic/src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:59`,
   `spring-realworld/src/main/java/io/spring/api/security/WebSecurityConfig.java:64`; graph has no middleware
   facts or ordered chain.
10. **Transaction rules (3 main occurrences, below five: no proposal; observed forms same).**
    `spring-petclinic/src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:44,54` (`@Transactional(readOnly=true)`) and
    `spring-realworld/src/main/java/io/spring/infrastructure/repository/MyBatisArticleRepository.java:20`
    (`@Transactional`); the graph has `transaction = required, read only` / `required` on
    exactly those methods (plus 7 test facts in petclinic). No proposal; class-level,
    explicit propagation, isolation and rollback rules did not occur in these projects.

## Old claims that the old code does not hold

- **`dto_extraction` full does not hold.** In `old-grafel/internal/custom/java/spring_request_response.go`
  the bare-command-object loop skips every parameter that has any annotation
  (`if srrAnnotatedParamRE.MatchString(param) { continue }`), so validated command objects
  are dropped: 5 of the 10 petclinic command-object parameters (`@Valid Owner` at
  `OwnerController.java:78,155`, `@Valid Pet` at `PetController.java:108,145`, `@Valid Visit`
  at `VisitController.java:98`) are not emitted by the old extractor.
- **`di_injection_point` full does not hold.** `old-grafel/internal/custom/java/di_graph.go`
  only regexes explicit constructors of stereotype-annotated classes and `@Autowired` fields
  inside such classes; it therefore misses 36 of the 49 observed injection points: 31 Lombok
  `@AllArgsConstructor` bean fields, 2 `@Autowired` fields of `JwtTokenFilter` (no stereotype
  annotation), and 3 validator `@Autowired` fields (no stereotype annotation).
- **`auth_coverage` full contradicts its own note.** The old detail records "cross-file
  SecurityConfig stays the documented source-scan gap"; in `spring-realworld` all 7
  authorization clauses are in `WebSecurityConfig.java` while the 19 endpoints are in seven
  other files, so the old same-file global rule stamping cannot cover any of this project's
  endpoints.
- **`request_validation` partial is consistent with its code**, but only covers handler
  parameters; the 25 field-level constraint annotations in these projects are outside it by
  its own note ("no field-level constraint recursion").

No ability here is `left out`: these are the "check first" groups of
`docs/plan/better-than-old.md`, not the operations or judgements groups.
