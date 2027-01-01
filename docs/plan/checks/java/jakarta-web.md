# Depth check: Jakarta Validation, Servlet, Transactions and WebSocket

Checked 2026-12-31 against two public Java projects, read only: `quarkus-quickstarts` (385 main Java files) and `spring-petclinic` (30 main Java files); tests excluded. Counts mean annotation occurrences or API call/declaration sites in `src/main/java`. Imports alone are not coverage: covered means a graph node, link or fact produced for the form. Lookalike annotations and APIs from other packages are counted separately and never mixed into Jakarta totals.

## Commands (every number)

```sh
. tools/env.sh
Q=<public quarkus-quickstarts checkout>
P=<public spring-petclinic checkout>
T=$(mktemp -d)
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/q"   # 703 files, 1453 functions, 3578 calls
GRAFEL_METRICS=0 ./grafel index "$P" "$T/p"   # 58 files, 195 functions, 823 calls

find "$Q" -path '*/src/main/java/*.java' | wc -l   # 385
find "$P" -path '*/src/main/java/*.java' | wc -l   # 30

for a in Valid NotBlank Size Pattern Email Min; do
  printf '%s ' "$a"
  rg -o --no-filename --glob '*.java' --glob '!**/src/test/**' "@$a\b" "$Q" "$P" | wc -l
done
# Valid 9, NotBlank 10, Size 5, Pattern 1, Email 1, Min 1
rg -l --glob '*.java' --glob '!**/src/test/**' 'import jakarta\.validation' "$Q" "$P" | wc -l  # 11
rg -n --glob '*.java' --glob '!**/src/test/**' '^\s*@WebServlet\b|extends HttpServlet|protected void do(Get|Post)\b' "$Q" "$P"
# 1 @WebServlet, 1 extends HttpServlet, 1 doGet, 1 doPost

for a in ServerEndpoint OnOpen OnClose OnError OnMessage PathParam; do
  printf '%s ' "$a"
  rg -o --no-filename "@$a\b" "$Q/websockets-quickstart/src/main/java" "$P" | wc -l
done
# ServerEndpoint 1, OnOpen 1, OnClose 1, OnError 1, OnMessage 1, PathParam 4
rg -o --no-filename '\bSession\b|sendObject' "$Q/websockets-quickstart/src/main/java" "$P" | sort | uniq -c
# Session 5 (1 import + 1 field type + 3 params), sendObject 1

rg -c --glob '*.java' --glob '!**/src/test/**' '^\s*@Transactional\b' "$Q" "$P" | awk -F: '{s+=$2; f++} END{print s, f}'
# Q 50 lines in 18 files (48 method + 1 Jakarta class + 1 JBoss class); P 2 lines in 1 file (Spring)

sqlite3 "$T/q/graph.db" "select count(*) from fact where key in ('validation','valid','constraint');"  # 0
sqlite3 "$T/p/graph.db" "select count(*) from fact where key in ('validation','valid','constraint');"  # 0
sqlite3 "$T/q/graph.db" "select count(*) from node n join file f on f.node=n.file where f.path like '%GreetingServlet.java' and n.kind=7;"  # 0
sqlite3 "$T/q/graph.db" "select count(*) from node where kind=7 and name like 'http:WS:%';"  # 0
sqlite3 "$T/q/graph.db" "select count(*) from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where f.key='transaction' and fi.path like '%/src/main/java/%';"  # 48
sqlite3 "$T/p/graph.db" "select count(*) from fact f join node n on n.id=f.subject join file fi on fi.node=n.file where f.key='transaction' and fi.path like 'src/main/java/%';"  # 2
```

Counted by reading without a command: the split of validation annotations across the two projects (`@NotBlank` 3 + 7, `@Size` 0 + 5, `@Valid` 4 + 5, `@Pattern`/`@Email`/`@Min` in one project each); the 48 Jakarta method-level `@Transactional` sites in 17 files plus 1 class-level site in `FruitResource` whose two unannotated methods (`get`, `getSingle`) are not emitted; the single JBoss `@Transactional` lookalike in `FlightService`; the 2 Spring `@Transactional(readOnly = true)` interface methods in `VetRepository`; the 2 Quarkus WebSocket Next modules and their 8 lookalike annotations.

## Counts

### Jakarta Validation

| Form | Source count (Q + P) | Current coverage | Support folder |
|---|---:|---|---|
| `@NotBlank` field/parameter constraint | 10 (3 + 7) in 6 files | 0 validation facts | none |
| `@Size` field/parameter constraint | 5 (0 + 5) in 3 files | 0 validation facts | none |
| `@Pattern` field constraint | 1 (0 + 1) | 0 validation facts | none |
| `@Email` parameter constraint | 1 (1 + 0) | 0 validation facts | none |
| `@Min` field constraint | 1 (1 + 0) | 0 validation facts | none |
| `@Valid` cascading/parameter validation | 9 (4 + 5) in 6 files | 0 validation facts; method/class nodes only | none |
| Other Jakarta constraints (`@NotNull`, `@NotEmpty`, `@Max`, `@Positive`, `@DecimalMin`, `@Digits`, `@Future`, `@Past`, `@AssertTrue`, `@AssertFalse`) | 0 | — | none |
| Custom constraint / `ConstraintValidator` | 0 | — | none |
| `@Validated` class/method | 0 | — | none |
| `Validator` injected field | 1 (1 + 0) | 0 validation facts | none |
| `validator.validate(book)` programmatic call | 1 (1 + 0) | normal `CALLS` link only; no validation fact | none |
| `ConstraintViolation` / `ConstraintViolationException` handling | 2 types in 1 file; 1 catch | outside import links only; no type node or validation fact | none |
| Spring `org.springframework.validation.Validator` / `validate(Object, Errors)` lookalike | 1 class (P) | not Jakarta; excluded | none |
| Liquibase `liquibase.validate()` lookalike | 1 call (Q) | not Jakarta; excluded | none |

Totals: 27 Jakarta validation annotation occurrences in 11 files (18 constraint annotations in 6 files plus 9 `@Valid` in 6 files), all 0 covered; plus 1 injected `Validator` field, 1 `validator.validate` call and 2 `ConstraintViolation` types in `BookResource`. No graph fact key for validation exists in either project.

### Jakarta Servlet

| Form | Source count (Q + P) | Current coverage | Support folder |
|---|---:|---|---|
| `@WebServlet` with literal `name` and `urlPatterns` | 1 (1 + 0) in 1 file | 0 HTTP endpoint nodes/facts; annotation import only | none |
| Servlet class extending `HttpServlet` | 1 | covered as `EXTENDS` to `outside ext:jakarta.servlet.http.HttpServlet` | none (Java external supertype link) |
| `HttpServlet.doGet` handler | 1 | function node exists; 0 HTTP endpoint/`IMPLEMENTS`; response API calls link outside | none |
| `HttpServlet.doPost` handler | 1 | function node exists; 0 HTTP endpoint/`IMPLEMENTS`; request/response API calls link outside | none |
| `@WebFilter` / `@WebListener` / `Filter` / listener | 0 | — | none |
| Other `do*` handlers (`doPut`, `doDelete`, `doHead`, `doOptions`, `doTrace`) | 0 | — | none |
| `HttpServletRequest` / `HttpServletResponse` parameter binding | 4 params on 2 methods (2 each) | parameter types recorded on function nodes; 0 binding facts | none |
| `ServletException`, `IOException` declarations | 1 `ServletException` import; 2 throws | outside import links only; throws emit no link | none |

Coverage: `GreetingServlet` has class and 2 function nodes, 1 `EXTENDS` link to the outside servlet base, and outside call links for `HttpServletResponse.setStatus`/`addHeader`/`getWriter` and `HttpServletRequest.getReader`; it has 0 endpoint nodes and 0 links to `http:GET:/servlet/hello` or `http:POST:/servlet/hello`.

### Jakarta WebSocket

| Form | Source count (Q + P) | Current coverage | Support folder |
|---|---:|---|---|
| `@ServerEndpoint` with literal path | 1 (1 + 0) in 1 file | 0 endpoint node/fact | none |
| `@OnOpen` handler method | 1 | function node exists; 0 `IMPLEMENTS`/handler fact | none |
| `@OnClose` handler method | 1 | function node exists; 0 `IMPLEMENTS`/handler fact | none |
| `@OnError` handler method | 1 | function node exists; 0 `IMPLEMENTS`/handler fact | none |
| `@OnMessage` handler method | 1 | function node exists; 0 `IMPLEMENTS`/handler fact | none |
| `jakarta.websocket.server.PathParam` parameter | 4 | 0 binding facts; JAX-RS `@PathParam` (6) is a separate lookalike | none |
| `Session` type / broadcast API | 4 code uses (1 field type, 3 handler params) + 1 `sendObject` call | field not emitted; method param types on nodes; internal `broadcast` calls only | none |
| `@ClientEndpoint`, `@OnBinaryMessage`, `WebSocketContainer` / programmatic endpoint | 0 | — | none |
| Quarkus WebSocket Next (`io.quarkus.websockets.next`): `@WebSocket` 2, `@OnOpen` 2, `@OnClose` 2, `@OnTextMessage` 2 | 8 annotations in 2 modules | not Jakarta; 0 facts; excluded from Jakarta totals | none |

Coverage: `ChatSocket` has class and function nodes plus 3 internal calls to `broadcast`; 0 `http:WS:` endpoint nodes in either project and no WebSocket fact.

### Jakarta Transactions

| Form | Source count (Q + P) | Current coverage | Support folder |
|---|---:|---|---|
| Method-level bare `jakarta.transaction.Transactional` | 48 (48 + 0) in 17 files | 48 `transaction = required` facts, emitted by simple annotation name through the Spring rule, not Jakarta-owned | `support/jvm/spring/transaction/` (applies to Jakarta files) |
| Class-level `jakarta.transaction.Transactional` | 1 (1 + 0) in 1 file | not emitted; its 2 methods without own annotation (`get`, `getSingle`) get no fact; its 3 own-annotated methods have 3 facts | none for Jakarta; `support/jvm/spring/transaction/` method rule only |
| `@Transactional` attributes (`propagation`, `rollbackOn`, `dontRollbackOn`, `readOnly`) on Jakarta annotation | 0 | — | none |
| Spring `@Transactional(readOnly = true)` lookalike | 2 in 1 file (P) | 2 facts `required, read only`; Spring-owned | `support/jvm/spring/transaction/` |
| JBoss `org.jboss.stm.annotations.Transactional` class-level lookalike | 1 in 1 file (Q) | 0 facts; excluded | none |
| Programmatic Jakarta `UserTransaction` / `java:comp/UserTransaction` | 0 | — | none |
| Programmatic JTA in `jta-quickstart` (`com.arjuna` `TransactionManager` begin/commit/getTransaction 9 calls; `jakarta.transaction.Transaction`/`Status` types) | 1 file; 9 chain calls, 10 status comparisons, 1 `getStatus()` | method/function nodes and call links only; 0 transaction facts | none |
| Standard `jakarta.transaction.TransactionManager` API | 0 | — | none |

Totals: 49 Jakarta annotation occurrences in 17 files (48 method-level + 1 class-level); 48 method-level facts exist but through the Spring folder; 1 class-level annotation and 2 effective methods are missing.

## Ranked gaps

Ranked by missing graph value per bounded task: largest uncovered annotation surface first, then endpoint coverage that joins existing HTTP/`WS` normal forms, then the transaction ownership/class-level gap whose method facts already exist. Frequencies are the counts above.

| Rank | Missing form | Frequency | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | Jakarta Validation constraint and `@Valid` annotations on fields, parameters and methods | 27 annotation sites in 11 files (18 constraints + 9 `@Valid`), 0 facts | none; new `support/jvm/jakarta/validation/` (`about.yaml`, `rules.yaml`, `example/`) | Emit one `validation` fact per `jakarta.validation.constraints.*` annotation and per `@Valid` site on the enclosing type/function/parameter, with constraint simple names and literal limits where bounded; no fact for another package's same simple name. Folders: `support/jvm/jakarta/validation/`, plus the Java parameter-annotation hook (see `docs/plan/checks/java/spring-web.md` rank 1) because Java rules ignore parameter annotations. | Add example `Book` with `@NotBlank String title`, `@Size(max = 30) String author`, `@Pattern(regexp = "\\d+") String phone`, and `void validate(@Valid Book book)` with a plain field/method negative. Expected graph has the constraint/valid facts on the class, fields/parameter and method; `python3 tools/examples.py jvm/jakarta/validation` passes; real corpus gains 27 validation facts (10 `@NotBlank`, 5 `@Size`, 9 `@Valid`, and 1 each `@Pattern`/`@Email`/`@Min`) without changing endpoints; negative has no fact. Edge cases: `@Valid @Email @RestQuery String email` gives both facts; `jakarta.validation.constraints` only; Spring `Validator` and `liquibase.validate()` give nothing. |
| 2 | `@WebServlet` class mapping and `HttpServlet` `doGet`/`doPost` handlers as HTTP endpoints | 1 class, 1 literal `urlPatterns`, 2 handlers; 0 endpoint nodes/links | none; new `support/jvm/jakarta/servlet/` (`about.yaml`, `rules.yaml`, `example/`) | On a class extending `jakarta.servlet.http.HttpServlet` with literal `@WebServlet(urlPatterns = ...)` or `value` (string or string array), emit existing `http_endpoint_definition` nodes for each literal path and `IMPLEMENTS` links from `doGet`/`doPost`/`doPut`/`doDelete` handlers to the matching verb endpoint; reuse the JAX-RS endpoint name form. | Add example `@WebServlet(urlPatterns = "/items") class ItemServlet extends HttpServlet { protected void doGet(HttpServletRequest req, HttpServletResponse resp) {} protected void doPost(...) {} }` plus a plain class with `doGet` and a dynamic `urlPatterns = PATH` negative. Expected graph has `http:GET:/items` and `http:POST:/items`, `ItemServlet.doGet -IMPLEMENTS-> http:GET:/items`, `ItemServlet.doPost -IMPLEMENTS-> http:POST:/items`; `python3 tools/examples.py jvm/jakarta/servlet` passes; real `GreetingServlet` gains 2 endpoints (`http:GET:/servlet/hello`, `http:POST:/servlet/hello`) and 2 `IMPLEMENTS` links while its existing `EXTENDS` link stays; negatives give nothing. Edge cases: `@WebServlet(name = "ServletGreeting", urlPatterns = "/servlet/hello")` uses only address attributes; dynamic/empty paths give no endpoint; `doGet` on a class not extending `HttpServlet` gives nothing; do not guess verbs for methods without a handler. |
| 3 | `@ServerEndpoint` literal path plus `@OnOpen`/`@OnClose`/`@OnError`/`@OnMessage` lifecycle handlers | 1 class, 4 handler methods, 4 `PathParam` params; 0 `http:WS:` endpoints/facts | none; new `support/jvm/jakarta/websocket/` (`about.yaml`, `rules.yaml`, `example/`) | Emit the existing `http:WS:<path>` endpoint for a literal `jakarta.websocket.server.ServerEndpoint` path, `IMPLEMENTS` links from the annotated lifecycle methods, and a `websocket-handler` fact (`open|close|error|message`) per method; do not invent HTTP verbs or endpoints for dynamic paths; only `jakarta.websocket` annotations count, not Quarkus WebSocket Next. | Add example `@ServerEndpoint("/chat/{username}") class ChatSocket { @OnOpen void onOpen(Session s){} @OnClose void onClose(Session s){} @OnError void onError(Session s, Throwable t){} @OnMessage void onMessage(String m){} }` plus a plain `@OnMessage` negative and `@ServerEndpoint(dynamicPath)` negative. Expected graph has `http:WS:/chat/{username}`, 4 `IMPLEMENTS` links and 4 handler facts; `python3 tools/examples.py jvm/jakarta/websocket` passes; real `ChatSocket` gains 1 endpoint, 4 links/facts; negatives give no endpoint/fact; `@PathParam` binding remains a CDI/parameter fact gap. Edge cases: methods without `@ServerEndpoint` on the class get no endpoint; overloaded `@OnMessage` methods each keep a handler fact; non-Jakarta `@OnMessage` gives nothing. |
| 4 | Jakarta Transactions ownership and class-level `@Transactional` inheritance | 49 annotation sites (48 method + 1 class-level); 48 method facts exist via Spring; 1 class-level + 2 effective methods missing; 1 JBoss lookalike | `support/jvm/spring/transaction/` (simple-name match); new `support/jvm/jakarta/transaction/` needed for ownership | Add `support/jvm/jakarta/transaction/` with a package-qualified `jakarta.transaction.Transactional` rule and gate the Spring rule to Spring files/imports; emit the existing `transaction` fact on the class for class-level annotation or inherit `required` to its unannotated methods, keeping the 48 method facts unchanged and excluding `org.jboss.stm.annotations.Transactional`. | Add a Jakarta example `@Transactional class Service { public void a(){} public void b(){} }` with a JBoss `@Transactional` class negative. Expected graph gives `transaction = required` on `Service` and inherited `transaction = required` facts on `a` and `b`, and none for the JBoss lookalike; separately verify the Spring regression that petclinic `VetRepository.findAll` keeps `required, read only` (do not mix Spring `readOnly` into the Jakarta example); `python3 tools/examples.py jvm/jakarta/transaction` passes; real corpus keeps 48 method facts and adds class-level/`get`/`getSingle` coverage (2 inherited methods), with 0 JBoss facts; Spring lookalike stays 2. Edge cases: `javax.transaction.Transactional` mirrors when observed; `rollbackOn`/`dontRollbackOn` values are not guessed; class-level annotation does not duplicate facts on methods that already have one; method-level annotation wins over class-level. |
| 5 | Programmatic Jakarta Validation (`Validator` field, `validate(Book)` call, `ConstraintViolationException` catch) | 1 injected field + 1 call + 2 violation types in 1 file, 0 facts | none; same `support/jvm/jakarta/validation/` folder as rank 1 | Emit a `validation = manual <Type>` fact on the caller method when a `jakarta.validation.Validator.validate(arg)` call has a known argument type, and a `called by = Validation, for errors` fact on the catch handler or enclosing method for `ConstraintViolationException`; leave unknown/untyped arguments without a guessed type. | Add example `@Inject Validator validator; Result run(Book book) { Set<ConstraintViolation<Book>> v = validator.validate(book); return ...; }` and `catch (ConstraintViolationException e) { ... }` plus `liquibase.validate()` negative. Expected graph has `validation = manual Book` on `run` and the error fact on the catch/method; `python3 tools/examples.py jvm/jakarta/validation` passes; real `BookResource` gains facts on `tryMeManualValidation` and `tryMeServiceMethodValidation`; negatives give nothing. Edge cases: `validate(null)` or unknown variable type gives no type; `validator.validateProperty`/`validateValue` forms when observed; `ConstraintViolation` construction/printing gives no validation fact; injection of the `Validator` field itself is CDI (`support/jvm/jakarta/cdi/`), not this gap. |

## Open

- Only these two public Java projects were available; Jakarta Servlet has one file and Jakarta WebSocket has one Jakarta module, so their frequencies are sample limits. Measure on larger public Java web projects before spending on Servlet/WebSocket breadth beyond the bounded candidates above.
- `web.xml` servlet/filter mappings, async servlet `AsyncContext`, HTTP/2 push, Jakarta WebSocket `@ClientEndpoint`, WebSocket subprotocol/encoder-decoder classes and programmatic `WebSocketContainer` have 0 observed sites and are outside these bounded counts.
- Quarkus WebSocket Next (`io.quarkus.websockets.next`: `@WebSocket`, `@OnOpen`, `@OnClose`, `@OnTextMessage`, 2 modules, 8 annotations) is not Jakarta WebSocket; it is counted as a lookalike and not ranked here. If wanted, it needs its own support folder after the Jakarta WebSocket model.
- Programmatic JTA in `jta-quickstart` uses `com.arjuna.ats.jta.TransactionManager` (9 chain calls) and `jakarta.transaction.Transaction`/`Status` types; standard `jakarta.transaction.UserTransaction`/`TransactionManager` uses 0. It is implementation-specific and not a Jakarta standard form in this sample.
- XML mappings, annotation attributes not observed, test classes, generated sources and imports without a produced link/fact are outside these counts.
