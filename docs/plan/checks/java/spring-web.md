# Check on real projects: Spring Web MVC and WebFlux

Checked 2026-12-31 against two public projects: `spring-petclinic` (servlet Spring MVC via
`spring-boot-starter-webmvc`) and `quarkus-quickstarts` (the `spring-security-quickstart` and
`spring-web-quickstart` modules, which use `quarkus-spring-web`, Spring MVC annotations on
Quarkus REST). "True" is read from source (`git grep` and reading), never from grafel.
Frequency is the number of occurrences in main code of those two projects. Neither project
depends on Spring WebFlux or uses functional routes (`RouterFunction`/`RouterFunctions`), so
WebFlux-only forms have observed frequency 0 here and are marked as not sampled; no other
project was available.

Counting rules:
- An endpoint is a controller method with a method mapping annotation (`@GetMapping`,
  `@PostMapping`, `@PutMapping`, `@DeleteMapping`, `@PatchMapping`, method-level
  `@RequestMapping`); HTTP client interfaces (`RegisterRestClient`, `FeignClient`) are not
  endpoints.
- A request-mapping form is counted once per mapped method; controller classes are counted
  separately.
- An argument-binding site is a handler-method parameter using a binding or validation
  annotation, an unannotated command object, or a `BindingResult`. `@ModelAttribute` provider
  methods are counted separately from the one `@ModelAttribute` handler parameter.
- Functional routes are literal `RouterFunctions`/`RouterFunction` registrations that create an
  endpoint with a handler; annotations, XML and tests are outside this count.

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1168
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/spring-petclinic $T/petclinic
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/quarkus-quickstarts $T/quarkus
P=~/Developer/grafel-work/corpora/spring-petclinic; Q=~/Developer/grafel-work/corpora/quarkus-quickstarts
git -C $P grep -E '@(Controller|RestController)(\(|$|[[:space:]])' -- '*.java' | grep -v '/test/' | wc -l  # 6
git -C $Q grep -E '@(Controller|RestController)(\(|$|[[:space:]])' -- '*.java' | grep -v '/test/' | wc -l  # 2
git -C $P grep -E '@RequestMapping\(' -- '*.java' | grep -v '/test/' | wc -l  # 1
git -C $Q grep -E '@RequestMapping\(' -- '*.java' | grep -v '/test/' | wc -l  # 2
git -C $P grep -E '@(GetMapping|PostMapping)(\(|$)' -- '*.java' | grep -v '/test/' | wc -l  # 17
git -C $Q grep -E '@(GetMapping|PostMapping)(\(|$)' -- '*.java' | grep -v '/test/' | wc -l  # 2
git -C $P grep -nE '@GetMapping\(\{' -- '*.java' | grep -v '/test/'  # 1 line: VetController.java:72
git -C $Q grep -nE '@GetMapping$' -- '*.java' | grep -v '/test/'     # 1 line: GreetingController.java:13
git -C $P grep -oE '@PathVariable(\(|[[:space:]])' -- '*.java' | grep -v '/test/' | wc -l  # 9
git -C $Q grep -oE '@PathVariable(\(|[[:space:]])' -- '*.java' | grep -v '/test/' | wc -l  # 1
git -C $P grep -oE '@RequestParam(\(|[[:space:]])' -- '*.java' | grep -v '/test/' | wc -l  # 2
git -C $P grep -oE '@ModelAttribute(\(|[[:space:]])' -- '*.java' | grep -v '/test/' | wc -l  # 7
git -C $P grep -nE '@Valid[[:space:]]' -- '*.java' | grep -v '/test/' | wc -l  # 5
git -C $P grep -E 'BindingResult result' -- '*.java' | grep -v '/test/' | wc -l  # 6
git -C $P grep -nE 'Owner owner' -- '*.java' | grep -v '/test/'       # 4 handler params by reading
git -C $P grep -nE '(^|[^A-Za-z])(RouterFunction|RouterFunctions|WebFlux|ServerResponse|HandlerFunction)([^A-Za-z]|$)' -- '*.java' | grep -v '/test/' | wc -l  # 0
git -C $Q grep -nE '(^|[^A-Za-z])(RouterFunction|RouterFunctions|WebFlux|ServerResponse|HandlerFunction)([^A-Za-z]|$)' -- '*.java' | grep -v '/test/' | wc -l  # 0
git -C $P grep -nE 'webflux|webmvc|starter-web' -- 'pom.xml' 'build.gradle'  # spring-boot-starter-webmvc only
git -C $Q grep -nE 'spring-webflux|quarkus-spring-web' -- '*pom.xml'  # quarkus-spring-web in two modules
sqlite3 $T/petclinic/graph.db "select count(*) from node where kind=7;"  # 17
sqlite3 $T/petclinic/graph.db "select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7;"  # 17
sqlite3 $T/quarkus/graph.db "select count(*) from node n join file f on f.node=n.file where n.kind=7 and (f.path like 'spring-security-quickstart/%' or f.path like 'spring-web-quickstart/%');"  # 2
sqlite3 $T/quarkus/graph.db "select n.name from node n join file f on f.node=n.file where n.kind=7 and (f.path like 'spring-security-quickstart/%' or f.path like 'spring-web-quickstart/%') order by n.name;"  # http:GET:/greeting, http:GET:/greeting/{name}
sqlite3 $T/petclinic/graph.db "select count(*) from fact f join node n on n.id=f.subject where n.kind=7;"  # 0 endpoint facts
sqlite3 $T/petclinic/graph.db "select count(*) from fact where key in ('binding','bindings','path-variable','request-param','model-attribute','valid','parameter');"  # 0
sqlite3 $T/quarkus/graph.db "select count(*) from fact where key in ('binding','bindings','path-variable','request-param','model-attribute','valid','parameter');"  # 0
```

Counted by reading, without a command: 6 endpoints use a class-level `@RequestMapping` prefix
(`PetController` 4, both Quarkus controllers 2), 5 of those join a method path and 1 is a bare
method mapping under the class prefix; 13 petclinic endpoints use an absolute method path;
`@ModelAttribute` is 6 provider methods plus 1 handler parameter; the 6 `BindingResult` params
are 5 paired with `@Valid` and 1 without `@Valid`; the 4 unannotated command-object params are
all `Owner owner`.

## Counts

### Coverage

| Form | True | Found | Missing | Wrong |
|---|---:|---:|---:|---:|
| Spring MVC controller endpoints with handler (`IMPLEMENTS`) | 19 | 19 | 0 | 0 |
| — `spring-petclinic` | 17 | 17 | 0 | 0 |
| — `quarkus-quickstarts` (`spring-security`, `spring-web`) | 2 | 2 | 0 | 0 |
| Controller classes carrying mapped endpoints (`@Controller` 6, `@RestController` 2) | 8 | 8 | 0 | 0 |
| Request-mapping endpoints (annotation + class prefix path) | 19 | 19 | 0 | 0 |
| WebFlux annotated controller endpoints | 0 | 0 | 0 | 0 |
| Argument/model binding facts (annotations, defaults, names, command objects, results, provider methods) | 34 sites | 0 | 34 | 0 |
| Spring WebFlux functional route endpoints with handler | 0 | 0 | 0 | 0 |

The 17 petclinic endpoints are all found with the correct verb, address, function and source
line (`WelcomeController.java:25`, `CrashController.java:31`, `OwnerController.java:72,77,89,94,149,154,179`,
`PetController.java:100,107,139,144`, `VisitController.java:90,97`, `VetController.java:45,72`).
The 2 Quarkus endpoints are `GreetingController.hello` -> `http:GET:/greeting` at
`spring-security-quickstart/.../GreetingController.java:13` and
`spring-web-quickstart/.../GreetingController.java:34` -> `http:GET:/greeting/{name}`. Both join
the class-level `@RequestMapping("/greeting")` correctly. Wrong: 0 on both projects.

### Forms and current support

All covered forms are in `support/jvm/spring/mvc/` (`about.yaml`, `rules.yaml`,
`example/`); the rule `spring-mvc-endpoint` reads class annotations `Controller`/`RestController`,
class `RequestMapping` path prefixes, method mapping annotations and joins the paths.

| Form | Frequency | Found | Current support folder / coverage |
|---|---:|---:|---|
| `@Controller` class with mapped methods | 6 | 6 | `support/jvm/spring/mvc/` |
| `@RestController` class with mapped methods | 2 | 2 | `support/jvm/spring/mvc/` |
| Class-level `@RequestMapping("/prefix")` prefix | 3 classes (6 endpoints) | 6 | `support/jvm/spring/mvc/` |
| `@GetMapping` method | 14 | 14 | `support/jvm/spring/mvc/` |
| `@PostMapping` method | 5 | 5 | `support/jvm/spring/mvc/` |
| Method path joined to class prefix (`"/{name}"`, `"/pets/new"`, ...) | 5 | 5 | `support/jvm/spring/mvc/` |
| Bare method mapping using only class prefix (`@GetMapping`) | 1 | 1 | `support/jvm/spring/mvc/` |
| Single-element array path (`@GetMapping({ "/vets" })`) | 1 | 1 | `support/jvm/spring/mvc/` |
| Absolute method path without class prefix | 13 | 13 | `support/jvm/spring/mvc/` |
| Method-level `@RequestMapping`, `@PutMapping`, `@DeleteMapping`, `@PatchMapping` | 0 observed | 0 | rule declares them; not sampled here |
| Multi-path arrays, `params`/`headers`/`consumes`/`produces` conditions, composed annotations | 0 observed | 0 | not sampled here |
| `@PathVariable` parameter (named, `name=`, implicit, `required=false`) | 10 (9 P, 1 Q) | 0 binding facts | `support/jvm/spring/mvc/` only emits the endpoint; annotation imports appear as outside imports |
| `@RequestParam(defaultValue = "1")` parameter | 2 | 0 binding facts | same |
| `@ModelAttribute` (6 provider methods + 1 handler parameter) | 7 | 0 binding facts | same; `@ModelAttribute` methods emit no `called by` fact |
| `@Valid` command/form parameter | 5 | 0 binding facts | same |
| Unannotated command/form object parameter (`Owner owner`) | 4 | 0 binding facts | same |
| `BindingResult` parameter | 6 | 0 binding facts | same |
| WebFlux annotated controller | 0 observed | 0 | same rule uses `org.springframework.web.bind.annotation`, which WebFlux also uses; no WebFlux project checked |
| WebFlux functional route (`RouterFunctions.route()`/`route(GET(...), handler)`) | 0 observed | 0 | no folder or rule; new `support/jvm/spring/webflux/` would own it |

Current graph evidence for argument binding: function nodes record only parameter types in
`extra` (for example `processFindForm` has `int;Owner;BindingResult;Model;RedirectAttributes`),
never the annotation, name, default or binding source; endpoint nodes have 0 facts; neither
graph has a binding fact key. Annotation imports such as `PathVariable`, `RequestParam` and
`RequestBody` are present only as `IMPORTS` links to `outside ext:...`.

## Ranked gaps

Ranked by observed frequency of the primary form (rank 2 reports its 6 paired `BindingResult`
params beside its 9 command objects); the functional-route gap has no real occurrence in the
two available projects and is listed last for that reason. Each candidate is a bounded first
task, not a full binding/route model.

| Rank | Missing form | Frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | Handler parameter bindings: `@PathVariable` 10 + `@RequestParam` 2 | 12 | `support/jvm/spring/mvc/` (only endpoint node + `IMPLEMENTS`; parameter annotations extracted but ignored; 0 facts) | Expose method parameter annotations to Java rules and emit one fact per bound parameter on the handler function, e.g. `binding = path ownerId` and `binding = query page default=1`. Folders: `src/languages/java/extract/extract.blood`, `src/languages/java/nodes/link_nodes_calls.blood` (or shared link rules), `support/jvm/spring/mvc/rules.yaml`, `support/jvm/spring/mvc/example/`. | Extend the example `UserController` with `@GetMapping("/{id}") User get(@PathVariable long id, @RequestParam(defaultValue = "1") int page)`. Expected graph keeps `endpoint http:GET:/users/{id}` and adds `binding = path id`, `binding = query page default=1` on `UserController.get`; `python3 tools/examples.py jvm/spring/mvc` passes. On the two real projects 10 path-variable and 2 request-param facts appear, 19 endpoints and all existing links stay unchanged. Edge cases: `@PathVariable("ownerId")`, `@PathVariable(name = "petId", required = false)`, implicit `@PathVariable int petId`; literal `defaultValue` kept, dynamic default omitted; non-controller methods and unresolved names give no fact; `required=false` does not invent a default. |
| 2 | Command/form object binding and validation: 9 command objects (`@Valid` 5 + unannotated 4), with 6 `BindingResult` params | 9 command objects (6 results) | `support/jvm/spring/mvc/` (0 facts) | Emit handler facts for command objects and validation results, e.g. `form = Owner` / `form = Owner valid` and `binding-result = BindingResult`; function parameter types are already known, so the task reads parameter annotations and types, not field assignments. Folders: `support/jvm/spring/mvc/rules.yaml`, `support/jvm/spring/mvc/example/` plus the same Java parameter hook as rank 1 if not merged. | Add an example handler `create(@Valid Owner owner, BindingResult result, Owner form)`; expected graph has command-object facts and one result fact, and `processFindForm` (`Owner owner, BindingResult result`, no `@Valid`) still gives a non-valid form fact. Real petclinic gives 9 command-object facts (5 valid, 4 unvalidated) and 6 result facts; endpoints stay 19. Edge cases: multiple command objects; framework args (`Model`, `ModelMap`, `RedirectAttributes`, `WebDataBinder`) are not command objects; `@Valid` without `BindingResult` still records valid; `@ModelAttribute Owner` is handled by rank 3/1 without double count. |
| 3 | `@ModelAttribute` model binding (6 provider methods + 1 handler parameter) | 7 (6 methods, 1 param) | `support/jvm/spring/mvc/` (method annotation visible; no rule) | Add a rule for method-level `@ModelAttribute` provider methods that emits `called by = Spring, fills model <name>` from the literal annotation value/name, plus the handler-parameter form through rank 1/2 metadata. Folders: `support/jvm/spring/mvc/rules.yaml`, `support/jvm/spring/mvc/example/` (and Java parameter hook for the handler parameter). | Example `@ModelAttribute("types") Collection<PetType> populatePetTypes()` gives a `called by` fact with `types`; petclinic gains facts for `owner` (OwnerController), `types`, `owner`, `pet` (PetController), `visit`, `minVisitDate` (VisitController), all 6 provider methods, while the handler param `@ModelAttribute Owner owner` is covered by the parameter candidate; `python3 tools/examples.py jvm/spring/mvc` passes. Edge cases: literal vs `name=` argument; unnamed `@ModelAttribute` emits the fact without a guessed model name; non-controller classes and methods without `@ModelAttribute` unchanged; no endpoint is emitted for provider methods. |
| 4 | WebFlux functional routes (`RouterFunctions.route()` builders and `route(GET(path), handler)`) | 0 observed (no WebFlux dependency or `RouterFunction` in either project) | none; new `support/jvm/spring/webflux/` (`about.yaml`, `rules.yaml`, `example/`) plus a Java route-call reader | New support folder and narrow Java call rule for literal `RouterFunctions.route().GET("/hello", handler).build()` / `route(GET("/hello"), handler)` (and POST/PUT/DELETE/PATCH), emitting `http_endpoint_definition` and `IMPLEMENTS` from the named handler; no guessed verb/path for dynamic values. Because observed frequency is 0, hold implementation until a public WebFlux project is added or confirm the form on one before merge. | Add `support/jvm/spring/webflux/example/` with `RouterFunctions.route().GET("/hello", handler).build()` and `route(POST("/orders"), orderHandler)`. Expected graph: `endpoint http:GET:/hello` with `handler -IMPLEMENTS->`, `endpoint http:POST:/orders` with `orderHandler -IMPLEMENTS->`; `python3 tools/examples.py jvm/spring/webflux` fails before and passes after. Both existing projects stay at 0 functional endpoints and all 19 MVC endpoints unchanged. Edge cases: chained builder methods in any order; `GET("/a").GET("/b")` gives two endpoints; method reference or lambda handler (lambda has no named function, so endpoint without link or no endpoint as settled); unknown path/verb or non-`RouterFunctions` builder gives nothing; `RouterFunctions.resources`/static routes and `nest` are out of scope for the first task. |

Note: the example's existing `UserController.getByEmail` also has `@PathVariable String email` and gains `binding = path email`; the example has no `Owner` or `PetType` type (only `User`), so add one or use `User`.
