# Go web and gRPC depth check

Checked 2026-12-31. Current Go web support is Gin, Echo and Chi in
`support/go/web/`; Fiber, gorilla/mux and gRPC/protobuf have no support folder.
This is an inventory before implementation, not a new rule set.

Local representative repositories (public, read only):

- `golang-gin-realworld-example-app` (Gin)
- `golang-echo-realworld-example-app` (Echo)
- `chi` (Chi library, `_examples/`, and tests)

No representative Fiber, gorilla/mux or Go gRPC/protobuf repository is present
locally, and network access is disabled. Their frequencies are **not known**;
the forms listed for them come from the released grafel rule/test inventory and
are not counts from a real project. Four `.proto` files are present in the local
Java/C# corpora, but zero Go files contain gRPC server/client calls.

## Commands

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/T1159
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/golang-gin-realworld-example-app "$T/gin"
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/golang-echo-realworld-example-app "$T/echo"
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/chi "$T/chi"

# Production route calls (tests excluded)
grep -RhoE '\.(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS|Any)\(' ~/Developer/grafel-work/corpora/golang-gin-realworld-example-app --include='*.go' --exclude='*_test.go' | wc -l                 # 27
grep -RhoE '\.(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS|CONNECT|TRACE|Any)\(' ~/Developer/grafel-work/corpora/golang-echo-realworld-example-app --include='*.go' --exclude='*_test.go' | wc -l # 20
grep -RhoE '\.Group\(' ~/Developer/grafel-work/corpora/golang-gin-realworld-example-app --include='*.go' --exclude='*_test.go' | wc -l  # 9
grep -RhoE '\.Group\(' ~/Developer/grafel-work/corpora/golang-echo-realworld-example-app --include='*.go' --exclude='*_test.go' | wc -l # 6
grep -RInE '\.(Method|MethodFunc)\(' ~/Developer/grafel-work/corpora/chi/_examples --include='*.go' | wc -l  # 3
grep -RInE 'RegisterMethod\(' ~/Developer/grafel-work/corpora/chi/_examples --include='*.go' | wc -l    # 3
grep -RInE 'fiber\.New|gofiber/fiber' ~/Developer/grafel-work/corpora --include='*.go' | wc -l         # 0
grep -RInE 'gorilla/mux|mux\.NewRouter' ~/Developer/grafel-work/corpora --include='*.go' | wc -l       # 0
grep -RInE 'grpc\.NewServer|Register[A-Za-z0-9_]+Server|New[A-Za-z0-9_]+Client|grpc\.Dial|grpc\.NewClient' ~/Developer/grafel-work/corpora --include='*.go' | wc -l # 0
find ~/Developer/grafel-work/corpora -name '*.proto' | wc -l                                          # 4

# Graph counts (kind 7 endpoints; kind 4 IMPLEMENTS links to endpoints)
sqlite3 "$T/gin/graph.db" "select count(*) from node where kind=7; select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7;"   # 29, 31
sqlite3 "$T/echo/graph.db" "select count(*) from node where kind=7; select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7;"  # 39, 19
sqlite3 "$T/chi/graph.db" "select count(*) from node where kind=7; select count(*) from link l join node d on d.id=l.dst where l.kind=4 and d.kind=7;"   # 113, 121
```

## Counts

Rules for the tables: a route call is one verb call on a router/group (`GET`,
`Get`, `HandleFunc`, ...), including calls inside helper functions. The current
route table is `rules/needs/offers.json`; the support folder holds the
`about.yaml` and the checked example. All three support examples pass and
contain many more forms than the local repositories exercise (131, 38 and 35
endpoint nodes for Gin, Echo and Chi).

### Gin

Support folder: `support/go/web/gin/` (package `github.com/gin-gonic/gin`).
Current route rules: `rules/needs/offers.json` (Go Gin entry).

| Form in local repo | Frequency | Current coverage |
|---|---:|---|
| `r.GET/POST/PUT/DELETE("/p", h)` | 27 production route calls | Covered; covered by `offers.json` |
| `r.Group("/p")` plus cross-package `Register(v1.Group(...))` | 9 group calls | Covered; full prefix and handler links |
| Empty path `""` and `"/"` on a group | 5 duplicate pairs | Covered; normalized to one address |
| `:param` paths | 3 production paths | Covered; `{param}` |
| `v1.Use(...)` middleware | 2 production calls | Not an endpoint form; no endpoint change |
| `Any`, `Static`/`StaticFS`, `NoRoute`/`NoMethod` | 0 in local repo | `Any` is listed in `offers.json`; static and fallback handlers are not extracted |

Production result: 20 distinct production endpoints, all 20 present with a
handler link. The index has 29 endpoint nodes and 31 handler links in total; the
9 extra nodes are test-only routes or test mounts without the `/api` prefix
(`/users`, `/profiles`, `/login`, `/test`, ...), plus 3 links for `/test` from
three test mounts. No wrong production address or handler was found.

### Echo

Support folder: `support/go/web/echo/` (package `github.com/labstack/echo/v4`).
Current route rules: `rules/needs/offers.json` (Go Echo entry).

| Form in local repo | Frequency | Current coverage |
|---|---:|---|
| `e.GET/POST/PUT/DELETE("/p", h)` | 20 production route calls (19 app + 1 swagger handler) | Covered |
| `e.Group("/p", middleware...)` including multi-line middleware | 6 group calls | Covered; middleware argument does not break prefix resolution |
| Empty path `""` on a group | 4 production routes | Covered |
| `:param` paths | 9 production paths | Covered; `{param}` |
| `echoSwagger.WrapHandler` on `/swagger/*` | 1 route | Endpoint found as `/swagger/{}`; no app handler link because the handler is external |
| `Any`, `Static`/`File` | 0 in local repo | `Any` in `offers.json`; static/file not extracted |

All 19 application endpoints match source addresses and have handler links.
The graph's 39 endpoint nodes are those 19, the swagger endpoint, and 19
endpoint nodes read from `docs/swagger.json`; each of the 19 application names
is therefore present twice (source and document). No wrong application endpoint
was found.

### Fiber

Support folder: **none** (candidate `support/go/web/fiber/`).
Current rules: **none**; `rules/needs/offers.json` has no Fiber entry.

| Real form (released grafel inventory only) | Real frequency | Current coverage |
|---|---:|---|
| `app := fiber.New()`; `app.Get/Post/Put/Patch/Delete/Head/Options/All("/p", h)` | not known | Missing |
| `app.Group("/p")`; groups with middleware arguments | not known | Missing |
| `app.Use(...)`, `app.Static("/p", dir)`, `c.BodyParser` | not known | Missing |
| `func h(c *fiber.Ctx) error` handlers | not known | Missing |

### Chi

Support folder: `support/go/web/chi/` (packages `github.com/go-chi/chi/v5` and
`github.com/go-chi/chi`). Current route rules: `rules/needs/offers.json` (Go Chi
entry).

| Form in local repo (`chi` repo) | Frequency | Current coverage |
|---|---:|---|
| `r.Get/Post/Put/Patch/Delete/Head/Options/Connect/Trace("/p", h)` | 52 non-test example route calls (275 in tests) | Covered |
| `r.Route("/p", func(r chi.Router) {...})` including nested routes | 10 non-test example calls | Covered; prefixes compose |
| `r.Mount("/p", subRouter)` | 6 non-test example calls | Covered; mounted subrouter endpoints resolve |
| `r.Handle`, `r.HandleFunc`, verb-in-path `"GET /p"` | present in examples and support example | Covered; `Handle`/`HandleFunc` become `ANY` or the path verb |
| `r.With(mw).Get(...)`, `r.Group(func(r chi.Router) {...})` | present in examples and support example | Covered |
| `r.Method("GET", "/", h)`, `r.MethodFunc("LINK", "/link", h)` | 3 non-test example calls | **Missing**: no endpoint nodes for `/` or `/link` and `/woo` |
| `chi.RegisterMethod("LINK")` | 3 non-test example calls | **Missing**: custom method name registration is not read |

Graph totals: 113 endpoint nodes and 121 handler links, including tests and
examples. The missing custom-method calls are the only observed real route gap
in these three repositories.

### gorilla/mux

Support folder: **none** (candidate `support/go/web/gorilla-mux/`).
Current rules: **none**; no Go package entry in `rules/needs/offers.json`.

| Real form (released grafel inventory only) | Real frequency | Current coverage |
|---|---:|---|
| `r := mux.NewRouter()`; `r.HandleFunc("/p", h).Methods("POST")` | not known | Missing |
| `r.Handle("/p", h).Methods("GET", "POST")`; no `.Methods` means any verb | not known | Missing |
| `r.PathPrefix("/api").Subrouter()` and routes on the subrouter | not known | Missing |
| `r.Use(mw)`, `mux.Vars(r)` | not known | Missing |

### gRPC/protobuf

Support folder: **none** (candidate `support/go/web/grpc/`).
Current rules: **none**. `.proto` is not in `rules/endings.json`; the only Go
file ending in `src/core/languages.blood` is `.go`; no protobuf reader exists.

| Real form (released grafel inventory only) | Real frequency | Current coverage |
|---|---:|---|
| `.proto` `service Greeter { rpc SayHello(Req) returns (Resp); }` | not known (0 Go `.proto`; 4 `.proto` in Java/C# corpora) | Missing |
| `pb.RegisterGreeterServer(grpc.NewServer(), &server{})` | not known (0 Go call sites locally) | Missing |
| `func (s *server) SayHello(ctx, req) (*Resp, error)` handler | not known | Missing |
| `pb.NewGreeterClient(conn)` and `client.SayHello(ctx, req)` | not known | Missing |
| gRPC auth interceptors (`metadata.FromIncomingContext`, `codes.Unauthenticated`) | not known | Missing |

## Ranked gaps

Ranking rule: an observed gap in a local real repository comes first. Frameworks
with no local representative repository are provisional and must be measured on
a public repository before an implementation task is opened (expansion gate).
Static/fallback forms with zero local uses stay last.

1. **Chi custom method registration and route calls (`r.Method`, `r.MethodFunc`, `chi.RegisterMethod`).**
   Frequency: 3 route calls and 3 registrations in the local Chi examples; 0
   endpoints found for them. Current support folder: `support/go/web/chi/`.
   Bounded task candidate: recognise `r.Method("VERB", path, handler)` and
   `r.MethodFunc("VERB", path, handler)` as endpoints with the verb from the
   first argument, and accept custom verb names after `chi.RegisterMethod`
   without creating an endpoint for the registration itself.
   Folders: `src/languages/go/handlers.blood`, `rules/needs/offers.json`,
   `support/go/web/chi/example/`. Proof sketch: add `r.Method("GET", "/",
   Handler(customHandler))`, `r.MethodFunc("LINK", "/link", h)` and a
   lookalike `chi.RegisterMethod("LINK")` to the Chi example; expect endpoints
   `http:GET:/` and `http:LINK:/link` with handler links, no endpoint for the
   `RegisterMethod` call, and no endpoint for a non-literal verb or a
   non-router receiver. Run the Chi example and the real Chi repository; check
   that `_examples/custom-handler/main.go` and `_examples/custom-method/main.go`
   gain the three endpoints and no other graph lines change.

2. **gRPC/protobuf: no `.proto` recognition and no Go gRPC links.**
   Frequency: not known locally; 0 Go gRPC call sites and 4 `.proto` files in
   the local Java/C# corpora. Current support folder: none; candidate
   `support/go/web/grpc/`. Bounded first task candidate: add the smallest
   protobuf reader slice for service and RPC declarations (file ending, package,
   `service`, `rpc`, unary/streaming request-response types), producing stable
   gRPC endpoint names; do not add generated-client or server-method links in
   this slice. Folders: `rules/endings.json`, `src/core/languages.blood` or the
   documents reader chosen for `.proto`, `src/systems/documents/`,
   `support/go/web/grpc/example/`. Proof sketch: input `package hello; service
   Greeter { rpc SayHello(HelloRequest) returns (HelloReply); rpc Stream(stream
   Req) returns (stream Resp); }`; expect one endpoint for each RPC with the
   declared streaming shape and no endpoint for `message` fields, a commented
   `// rpc`, or an unclosed service block. Follow-up (separate task):
   `RegisterGreeterServer` and implementation methods link to those endpoints,
   and `NewGreeterClient` calls link as requests; measure both on a public Go
   gRPC repository before opening them.

3. **gorilla/mux: entire router form is missing.**
   Frequency: not known locally; 0 local Go files import `github.com/gorilla/mux`.
   Current support folder: none; candidate `support/go/web/gorilla-mux/`.
   Bounded task candidate: add Gorilla route extraction for `mux.NewRouter()`,
   `Handle`/`HandleFunc` with chained `.Methods(...)`, and
   `PathPrefix(...).Subrouter()` prefixes; no middleware modeling in this task.
   Folders: `support/go/web/gorilla-mux/`, `rules/needs/offers.json` or a small
   Go handler in `src/languages/go/handlers.blood`, example under the new
   support folder. Proof sketch: input `r := mux.NewRouter(); api :=
   r.PathPrefix("/api").Subrouter(); api.HandleFunc("/users/{id}", getUser).Methods("GET",
   "DELETE"); r.HandleFunc("/health", health)`; expect `GET /api/users/{id}` and
   `DELETE /api/users/{id}` with `getUser` links, and `ANY /health` (no guessed
   verb) with `health`; expect nothing for `r.Use(auth)`, a non-router receiver,
   or a dynamic `.Methods(verb)`. Measure on a public Gorilla repository first;
   check every new endpoint and handler link by reading the source.

4. **Fiber: entire router form is missing.**
   Frequency: not known locally; 0 local Go files import `github.com/gofiber/fiber`.
   Current support folder: none; candidate `support/go/web/fiber/`.
   Bounded task candidate: add Fiber route extraction for `fiber.New()`,
   title-case `Get/Post/Put/Patch/Delete/Head/Options/All`, `Group("/p")` with
   optional middleware arguments, and `func(c *fiber.Ctx) error` handlers.
   Folders: the new `support/go/web/fiber/` folder, `rules/needs/offers.json`
   or Go handler code, and its example. Proof sketch: input `app := fiber.New();
   api := app.Group("/api", logger); api.Post("/users", create); app.Get("/health",
   func(c *fiber.Ctx) error { return c.SendStatus(200) })`; expect `POST
   /api/users` linked to `create`, `GET /health` linked to the anonymous handler,
   and no endpoint for `app.Use(...)` or a non-Fiber receiver. Run the Fiber
   example and a public Fiber repository; check that `app.Static(...)` and
   WebSocket routes are recorded as follow-up gaps, not guessed endpoints.

5. **Gin static and fallback handlers are not extracted (watchlist; no local use).**
   Frequency: 0 local uses of `Static`, `StaticFS`, `NoRoute` or `NoMethod` in
   the Gin repository. Current support folder: `support/go/web/gin/` (route
   paths are covered). Bounded task candidate, only after a public Gin
   repository shows the form: extract `r.Static("/assets", "public")` and
   `r.StaticFS(...)` as GET routes and keep `NoRoute`/`NoMethod` as fallback
   endpoints with their handlers. Proof sketch: input `r.Static("/assets",
   "./public"); r.NoRoute(notFound)`; expect `GET /assets/*` (or the project's
   chosen wildcard form) with no handler link when the handler is a library
   directory handler, and a separate fallback endpoint for `notFound`; no
   endpoint for a non-router receiver. Do not open this task while the local
   frequency stays zero.

6. **Echo static/file routes are not extracted (watchlist; no local use).**
   Frequency: 0 local uses of `Static` or `File`; all 19 application routes and
   the one swagger route are found. Current support folder:
   `support/go/web/echo/`. Bounded task candidate, only after a public Echo
   repository shows the form: extract `e.Static("/assets", "public")` and
   `e.File("/favicon.ico", "public/favicon.ico")` as GET routes with no guessed
   handler when the handler is not a project function. Proof sketch: input
   `e.Static("/assets", "public"); e.File("/favicon.ico", "public/favicon.ico")`;
   expect `GET /assets/*` and `GET /favicon.ico`; no endpoint for
   `e.Use(...)` or a non-router receiver. Keep this below the observed Chi gap
   and below the unmeasured router families until a repository uses it.

## Open

- Fiber, gorilla/mux and Go gRPC/protobuf have no local representative
  repository. Their form lists above are inventories from the released grafel
  rules/tests, not real-use frequencies; index a public repository for each
  before opening implementation tasks.
- The Echo repository's `docs/swagger.json` adds 19 document endpoint nodes
  beside the 19 source routes. This duplication is a cross-document source
  issue, not an Echo router gap, and was not assigned a task here.
- Chi test and example routes account for most of its 113 graph endpoint nodes;
  production route coverage was checked on the example files and the support
  example, not on a private application.
