# Check on real projects: Express, Fastify and Koa

Checked 2026-12-31 against the current tree and the local public corpora. Scope:
routes, middleware, routers and handlers. This is a bounded inventory, not a
support change.

Express was counted on the public `node-express-realworld-example-app` checkout
at `30b68e1` (read only), by reading the route, controller and entry files and
by indexing it with the current `./grafel`. Fastify and Koa have no local public
checkout and no support folder; their real-use frequencies are **not known**
here and are not guessed.

## Counts

### Express (measured)

Index result on the public Express example: 40 files, 52 functions, 143 calls,
20 endpoint nodes (`kind=7`) and 20 `IMPLEMENTS` links. All 20 true endpoints
were found, with no wrong endpoint or handler link.

| Area | Real form | Frequency | Current coverage | Support folder / owner |
|---|---|---:|---|---|
| Routes | `router.get/post/put/delete('/path', handler)` and `app.get('/', handler)` | 20 routes: 8 GET, 6 POST, 2 PUT, 4 DELETE | 20/20 endpoints found; `:name` paths become `{name}` | No `support/typescript/web/express/` folder; hand-written `rules/needs/offers.json` (`express` entry), read by `src/systems/values/needs/offers.blood` |
| Routes | Multiline route call (`router.get(\n  '/path',\n  middleware,\n  handler,\n)`) | 12 of 20 route calls | 20/20 still found; line stays on the opening call | Same hand-written offer; no support folder |
| Routers | `const router = Router()`, `Router().use(...)` chains, `app.use(routes)`, `app.use('/prefix', router)` | 6 router instances (4 controllers, one `api` router, one root router); 6 router mount calls | 19 of 20 addresses include the `/api` mount (root `GET /` has none); chained `.use()` covered | Same hand-written offer; covered by `examples/typescript/express-router-mounted/` |
| Routers | Router factories, imported routers, direct `require('express').Router()` | Seen in the support examples, not in the measured repo | Covered by the example graph | `examples/typescript/express-router-mounted/` |
| Handlers | Inline `async (req, res, next) => { ... }` as final route argument | 20/20 routes | 20/20 `IMPLEMENTS` links; anonymous handler nodes named `handler of <VERB> <path>` | Same hand-written offer |
| Handlers | Named project function, imported named handler, array of handlers, last-argument handler | Seen in the example, not in the measured repo | Named/imported/array forms covered; the last handler gets `IMPLEMENTS` | `examples/typescript/express-router-mounted/`; `rules/needs/offers.json` uses `handler: -1` |
| Middleware | Route middleware before the handler: `router.get('/path', auth.optional, handler)` and `auth.required` | 17 of 20 route calls carry one middleware argument | Endpoint and handler are found, but the middleware is not represented on the route; no link says which middleware guards which endpoint | Not covered by the Express offer |
| Middleware | App-level middleware / mounts: `app.use(cors())`, `app.use(bodyParser.json())`, `app.use(express.static(...))`, error middleware arrow, `app.use(routes)` | 5 middleware/use calls plus 6 router mount calls (11 `.use` calls total) | Router mounts are followed; middleware calls are not represented as an app middleware chain, and the inline error middleware has no handler node | Not covered by the Express offer |
| Router extras | `router.param(...)`, `app.route('/x').get(...).post(...)`, route-level parameter options | Not observed in the measured repo | Not covered | No candidate until real use is counted |

### Fastify (not counted)

No local public checkout and no support folder. Current coverage is **none**:
no `fastify` entry in `rules/needs/offers.json`, no support example, and no
`support/typescript/web/fastify/` folder.

| Area | Candidate forms to count first | Frequency | Current coverage | Support folder / owner |
|---|---|---:|---|---|
| Routes | `fastify.get/post/...('/path', handler)` and `fastify.route({ method, url, handler })` | Not known | Not supported | None; would need `support/typescript/web/fastify/` plus an offer entry |
| Routers | `fastify.register(plugin, { prefix: '/api' })`, encapsulated plugins, `fastify-plugin` | Not known | Not supported | None |
| Middleware | `fastify.addHook(...)`, route options `preHandler` / `preValidation` / `onRequest` | Not known | Not supported | None |
| Handlers | Inline arrow, named function, method reference, plugin-instance method | Not known | Not supported | None |

### Koa (not counted)

No local public checkout and no support folder. Current coverage is **none**:
no Koa entry in `rules/needs/offers.json`, no support example, and no
`support/typescript/web/koa/` folder.

| Area | Candidate forms to count first | Frequency | Current coverage | Support folder / owner |
|---|---|---:|---|---|
| Routes | `router.get/post/...('/path', handler)` with `@koa/router` or `koa-router`; chained `router.route('/x').get(...).post(...)` | Not known | Not supported | None; would need `support/typescript/web/koa/` plus an offer entry |
| Routers | `router.prefix('/api')`, nested `router.use('/api', child.routes(), child.allowedMethods())`, `app.use(router.routes())` | Not known | Not supported | None |
| Middleware | `app.use(async (ctx, next) => {})`, `router.use(middleware)`, route-local middleware arguments before the handler | Not known | Not supported | None |
| Handlers | Inline async arrow, named middleware/handler, imported controller method | Not known | Not supported | None |

## Covered forms

- **Express routes and handlers:** `rules/needs/offers.json` plus
  `src/systems/values/needs/offers.blood`. The offer recognizes the `express`
  module, `express()` apps, `express.Router()` routers, `get/post/put/patch/delete/all`,
  `use` mounts, literal paths, the final handler argument, and arrays of
  handlers. `examples/typescript/express-router-mounted/` holds the router,
  mount, prefix, factory, array, wildcard and lookalike cases.
- **Express router mounting:** the same offer and example cover chained
  `Router().use(...)`, router factories and mounts across files. A router that
  is never mounted or a non-router `.use()` receiver adds no endpoint.
- **Express handler links:** the same offer creates endpoints and
  `IMPLEMENTS` links from named handlers and anonymous final handlers. This is
  covered by the public example’s 20/20 links and by the support example.
- **Express coverage limit:** there is no Express `support/` folder; its table
  entry is hand-written in `rules/needs/offers.json`, while the Go web
  frameworks already have `support/go/web/{gin,echo,chi}/` folders. Any new
  Express example should live in a new `support/typescript/web/express/` folder
  rather than adding another top-level example.

## Ranked gaps

Ranking uses observed frequency where a repository was counted. Fastify and Koa
are placed after the measured Express gap because their frequency is unknown,
not because their use is assumed small.

1. **Express route middleware chain (17 of 20 route calls in the measured repo).**
   Goal: a route call with arguments before the final handler records those
   middleware expressions on the endpoint without inventing a link to an
   unknown library. Project function middleware get their normalized names;
   external middleware such as `auth.required` is kept only as a literal name
   when the expression is statically readable, otherwise it is omitted.
   Folders: `rules/needs/offers.json` (route argument position or middleware
   range), `src/systems/values/needs/offers.blood`, new
   `support/typescript/web/express/example/`. Proof sketch: fixture
   `router.get('/x', requireAuth, handler)` plus a `app.use(logger)` case;
   expected endpoint `http:GET:/x`, its `middleware` fact naming `requireAuth`,
   `handler -IMPLEMENTS-> http:GET:/x`, and no `middleware` entry for a
   lookalike `cache.get('/key', requireAuth, handler)` or for an unknown
   router. Edge cases: two middleware arguments; middleware in an array;
   imported project middleware; external member middleware; dynamic expression
   omitted; middleware argument order must not change the final handler.

2. **Fastify basic routes and plugin prefixes (frequency not yet counted).**
   Goal: recognize a `fastify` app, `fastify.get/post/put/patch/delete/head/options/all('/path', handler)`,
   and `fastify.register(plugin, { prefix: '/api' })` where the literal prefix
   joins the plugin's route addresses. Folders: new
   `support/typescript/web/fastify/` (`about.yaml`, example),
   `rules/needs/offers.json`, `src/systems/values/needs/offers.blood` (object
   option prefix if the existing positional mount cannot express it), and a
   `--rules`-clean example. Proof sketch: plugin registers
   `app.get('/items', listItems)`, root registers it with prefix `/api`;
   expected `http:GET:/api/items` and `listItems -IMPLEMENTS-> http:GET:/api/items`;
   lookalikes are `app.register(plugin)` with no prefix (path stays `/items`),
   a non-Fastify object with `.get`, and an unknown prefix (no endpoint plus
   one open note). Edge cases: multiple routes in one plugin; nested plugin
   prefix; array or method handler; dynamic prefix leaves routes without a
   guessed prefix.

3. **Koa router route calls and literal prefix (frequency not yet counted).**
   Goal: recognize `@koa/router` and `koa-router` router values, route methods
   with a literal path and final handler, and `router.prefix('/api')` applied
   to routes on that router. Folders: new `support/typescript/web/koa/`
   (`about.yaml`, example), `rules/needs/offers.json`,
   `src/systems/values/needs/offers.blood` (prefix method on a router value),
   plus the support example. Proof sketch: `const r = new Router(); r.prefix('/api'); r.get('/items', listItems)`
   expects `http:GET:/api/items` with `listItems -IMPLEMENTS-> ...`; lookalikes
   are `app.use(async (ctx, next) => {})` (middleware, not a route),
   `r.get('/x', middleware, handler)` (final argument is the handler and
   middleware is not mistaken for the endpoint handler), and a non-router
   object with `.get`. Edge cases: `app.use(router.routes())` does not make a
   second route; nested `router.use('/api', child.routes(), child.allowedMethods())`
   is deferred until counted; prefix before versus after route registration;
   dynamic prefix gives no invented path.

4. **Fastify hooks and route middleware (frequency not yet counted).**
   Goal: after the route count, record `addHook('preHandler', fn)` and route
   option `preHandler`/`preValidation`/`onRequest` middleware on the affected
   routes or app without making them handlers. Folders:
   `support/typescript/web/fastify/example/`, `rules/needs/offers.json`,
   `src/systems/values/needs/offers.blood`. Proof sketch: one fixture with a
   route-level `preHandler` and one app-level hook; expected endpoints and
   handler `IMPLEMENTS` links unchanged, middleware fact on the route or app;
   lookalike `addHook('onClose', fn)` is not a request middleware. Edge cases:
   hook array; unknown hook name; route without hook; dynamic middleware omitted.

5. **Koa application and router middleware (frequency not yet counted).**
   Goal: record `app.use(middleware)` and `router.use('/prefix', middleware, router.routes())`
   as middleware/router composition without treating middleware as route
   handlers; join nested router prefixes when the child is passed to `router.use`.
   Folders: `support/typescript/web/koa/example/`, `rules/needs/offers.json`,
   `src/systems/values/needs/offers.blood`. Proof sketch: app uses an inline
   middleware and a router with a literal prefix; expected route address and
   handler link stay intact, middleware appears as a middleware fact on the
   route/app, and lookalike `ctx.get('header')` is not a route; `router.use('/api', child.routes())`
   joins the prefix once, not twice through `allowedMethods()`. Edge cases:
   middleware before/after routes; multiple middleware; unknown router; no
   endpoint for app-only middleware; dynamic prefix omitted.

## Open item

Fastify and Koa frequency is missing because there is no local public checkout
for either. The first follow-up before changing support for them is a read-only
count on one public repository each, using the same route/middleware/router/handler
split as the Express table above. Until then their rows stay **not known**.
