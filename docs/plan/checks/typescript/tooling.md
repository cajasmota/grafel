# Check depth: Vite/Webpack, Jest/Vitest, Socket.io/WebSocket, AWS SDK v3

Checked 2026-12-31 against public checkouts only: `dub` (583cebf; `apps/web`,
`packages/stripe-app`), `elk` (8b6ffc7), `full-stack-fastapi-template` (7578e89;
`frontend`), `node-express-realworld-example-app` (30b68e1), `vue-vben-admin`
(eb059db), and `vue3-realworld-example-app` (741c215). No program, support rule or
example was changed. Counts are source occurrences in those folders unless a row says
“repository examples”. No private repository name or path is used.

## Counts

Commands use `C` for the public corpus checkout folder and the seven project folders
above. `rg` is limited to `*.{ts,tsx,js,jsx,mjs,cjs,vue,mts,cts}`, with `node_modules`
and `.git` excluded; lockfiles are excluded from source counts.

```sh
C=/path/to/corpora
P=("$C/dub/apps/web" "$C/dub/packages/stripe-app" "$C/elk" "$C/full-stack-fastapi-template/frontend" "$C/node-express-realworld-example-app" "$C/vue-vben-admin" "$C/vue3-realworld-example-app")
T=("$C/dub/apps/web" "$C/elk" "$C/node-express-realworld-example-app" "$C/vue-vben-admin" "$C/vue3-realworld-example-app")
G=(--glob '*.{ts,tsx,js,jsx,mjs,cjs,vue,mts,cts}' --glob '!**/node_modules/**' --glob '!.git/**')
# Vite config and Vite-specific source forms
find "$C" -name 'vite.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' | wc -l                         # 9
find "$C" -name 'vite.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg -oP '\bdefineConfig\s*\(' | wc -l  # 9
find "$C" -name 'vite.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg -oP 'proxy\s*:\s*\{' | wc -l       # 6
find "$C" -name 'vite.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg -oP 'alias\s*:\s*\{' | wc -l       # 2
find "$C" -name 'vite.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg -oP 'plugins\s*:\s*\[' | wc -l      # 4
rg "${G[@]}" -o 'import\.meta\.env\.[A-Za-z0-9_]+' "${P[@]}" | wc -l          # 71 (43 files)
rg "${G[@]}" -o 'import\.meta\.glob' "${P[@]}" | wc -l                       # 33 (20 files)
rg "${G[@]}" -o 'import\.meta\.hot' "${P[@]}" | wc -l                        # 5 (5 files)
# Webpack
find "$C" -name 'package.json' -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg -l '"webpack"' | wc -l  # 0 manifests
find "$C" -name 'webpack.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' | wc -l # 0 configs

# Jest/Vitest: five projects with vitest or jest dependency
find "${T[@]}" -type f \( -name '*.test.*' -o -name '*.spec.*' -o -path '*/__tests__/*' \) -not -path '*/node_modules/*' -not -path '*/.git/*' | wc -l # 255
find "${T[@]}" -type f \( -name '*.test.*' -o -name '*.spec.*' -o -path '*/__tests__/*' \) -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg "${G[@]}" -oP '(?<![.\w$])(describe|it|test)\s*\(' | wc -l # 1867 in 241 files
find "${T[@]}" -type f \( -name '*.test.*' -o -name '*.spec.*' -o -path '*/__tests__/*' \) -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg "${G[@]}" -oP '(?<![.\w$])expect\s*\(' | wc -l # 3330
find "${T[@]}" -type f \( -name '*.test.*' -o -name '*.spec.*' -o -path '*/__tests__/*' \) -not -path '*/node_modules/*' -not -path '*/.git/*' -print0 | xargs -0 rg "${G[@]}" -oP '(?<![.\w$])vi\.(mock|fn|spyOn|doMock|hoisted)\b' | wc -l # 575
find "${T[@]}" -name 'vitest.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' | wc -l; find "${T[@]}" -name 'jest.config.*' -not -path '*/node_modules/*' -not -path '*/.git/*' | wc -l # 3 + 3

# Socket.io/WebSocket and AWS SDK v3 in public source
rg "${G[@]}" -l "from ['\"]socket\.io(-client)?['\"]|require\(['\"]socket\.io(-client)?['\"]\)" "${P[@]}" | wc -l # 0
rg "${G[@]}" -l "from ['\"]ws['\"]|require\(['\"]ws['\"]\)" "${P[@]}" | wc -l # 0
rg "${G[@]}" -o '\bnew\s+WebSocket\s*\(' "${P[@]}" | wc -l # 0
rg "${G[@]}" -l '@aws-sdk/' "${P[@]}" | wc -l # 0
# AWS SDK v3 in repository examples (no expected/open.txt there)
rg -l '@aws-sdk/' examples --glob '!**/expected/**' --glob '!**/package.json' | wc -l # 18
rg -l '@aws-sdk/' examples --glob '!**/expected/**' --glob '!**/package.json' | xargs rg -o 'new [A-Za-z0-9_]+Command\b' | wc -l # 31
rg -l '@aws-sdk/' examples --glob '!**/expected/**' --glob '!**/package.json' | xargs rg -o 'new [A-Za-z0-9_]+Command\b' | sed 's/.*new //' | sort -u | wc -l # 15 operations
```

### Vite / Webpack

Frequency is the number of real occurrences in the seven public project folders.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `import.meta.env.VITE_*` | 71 sites, 43 files | **Covered**: value follower resolves settings from `.env`/`.env.*`; proved by `examples/env-files` (`${VITE_CORE_API}` -> request) | none; generic code in `src/systems/values/build/env.blood`, `names.blood` |
| Vite config files / `defineConfig()` | 9 files, 9 calls | **Covered as TypeScript**: functions, imports and calls are indexed; no Vite-specific config facts | none; generic `src/languages/typescript/` |
| `import.meta.glob(...)` | 33 sites, 20 files (all `vue-vben-admin`) | **Missing**: pattern is not expanded, so matched modules/files are not imported or followed | none (`support/typescript/build/vite/` absent) |
| `server.proxy` | 6 configs, 6 `/api` entries, all with `ws: true` | **Missing**: proxy prefix and target make no address or request link | none |
| `resolve.alias` | 2 configs; 203 `@/` imports and 131 `src/` imports | **Missing as Vite alias**; these two projects also declare the same alias in `tsconfig.json` `paths`, which already cover the imports | none |
| `import.meta.hot` | 5 sites, 5 files | **Missing**: HMR callbacks are ordinary calls only; no hot-update link | none |
| Webpack manifests / configs / imports / plugins | 0 / 0 / 0 / 0 | **Not observed**; no Webpack task is justified by these checkouts | none |

### Jest / Vitest

Counted in the five projects that depend on `vitest` or `jest` (`dub/apps/web`, `elk`,
`node-express-realworld-example-app`, `vue-vben-admin`, `vue3-realworld-example-app`).
The Jest config in `dub/packages/stripe-app` has no tests; the six Playwright specs in
`full-stack-fastapi-template/frontend` are not Jest/Vitest and are excluded.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| Test/spec files as TypeScript | 255 files (247 Vitest, 8 Jest); 241 files with declarations | **Partial**: generic extractor indexes functions, imports and calls; calls inside a test callback attach to the file node, not to the test name | none; generic `src/languages/typescript/` |
| `describe` / `it` / `test` declarations | 1,867 sites in 241 files (Vitest 1,822; Jest 45; 334 `describe`, 1,173 `it`, 360 `test`) | **Missing as tests**: declarations are left out (`examples/typescript/spec-file-new-class`: `calls left out = 2`) and no test node or test title exists | none (`support/typescript/test/` absent) |
| `expect(...)` assertions / matchers | 3,330 sites | **Missing**: assertions are not modeled; only ordinary calls are visible | none |
| Vitest mocks/factories: `vi.mock/fn/spyOn/doMock/hoisted` | 575 sites in test files | **Partial**: calls are visible as calls to `outside`; no mock/factory relationship | none |
| Jest mocks: `jest.mock` | 1 site (helper `src/tests/prisma-mock.ts`; 0 in test/spec files) | **Partial**: ordinary `outside` call only | none |
| Config files | 3 Vitest + 3 Jest | **Missing**: `test.dir`, `include`, `setupFiles`, `globals`, transforms and environment are not read | none |

### Socket.io / WebSocket

Public source has 0 Socket.io imports/calls, 0 `ws` imports/calls, 0
`new WebSocket(...)` and 0 `WebSocketServer` calls in the seven JS/TS project folders.
One manifest (`elk`) declares a `ws` dependency but no source imports it; `socket.io`
appears only transitively in lockfiles (`dub`, `full-stack-fastapi-template`). Three
`new WebSocket` calls exist in HTML templates of a public Java quickstart, outside JS/TS
source, and are not counted here.

Repository examples are used to measure the already-covered client forms because public
JS/TS frequency is zero:

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `new WebSocket(literal/template/protocol)`, helper chains, `ReconnectingWebSocket`, `ws` default import, `import.meta.env` fallback | 9 JS files in `examples/websocket/web`; 6 client request forms covered | **Covered**: `src/systems/values/needs/websocket.blood` emits `http:WS:` requests; local class guard and unknown URL are not guessed (expected graph has no request for either) | none; generic code in `src/systems/values/needs/websocket.blood` |
| `new WebSocketServer(...)` (server) | 1 repository example site (`examples/websocket/web/node.js`); 0 public sites | **Missing**: `server()` and `WebSocketServer` make no endpoint/offer link | none; server offers exist only for Python Django Channels in `support/python/django/channels/` |
| Socket.io server: `new Server(httpServer)`, `io.on('connection')`, `socket.on/emit` | 0 public sites; 0 repository example sites | **Missing**: no Socket.io library type, event or server rule | none |
| Socket.io client: `io(url)`, `socket.on/emit` | 0 public sites; 0 repository example sites | **Missing**: no Socket.io client request or event link | none |

### AWS SDK v3

Public source has 0 imports from `@aws-sdk/` and 0 direct `@aws-sdk` manifest dependencies
(lockfiles contain transitive AWS SDK packages only). Coverage is therefore measured on
the 18 repository example files that use `@aws-sdk/*`:

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `new <Service>Client(...).send(new <Op>Command({...}))` command calls | 18 example files, 31 command sites, 15 operations (9 SendMessage, 6 BatchWrite, 2 each StartExecution/Publish/DeleteObject, 10 operations once) | **Covered**: command calls link to SQS/SNS/DynamoDB/S3/EventBridge/Step Functions/Cognito resources; no `expected/open.txt` exists in those examples | `support/cloud/aws/{sqs,dynamodb,s3,sns,events,stepfunctions,cognito}/` (resource metadata) + `rules/calls/aws.json` (operation table) + `src/systems/values/aws/aws_calls.blood` |
| Client wrappers, fields, chained `new Client().send`, batch keys, env/CDK-resolved names, helper returns | counted in the 31 command sites above | **Covered** by the examples (`aws-settings`, `aws-lambda-files`, `calls-values`, `cdk-orders`, `calls`); command bodies link from functions | same as above |
| AWS SDK v3 client type facts (`const sqs = new SQSClient({})`) | observed in the 18 example files; e.g. `field whole.ts.sqs: -` | **Missing**: field has no `SQSClient` type even though calls resolve | none; no TypeScript SDK library table |
| `getSignedUrl` (`@aws-sdk/s3-request-presigner`), `Upload` (`@aws-sdk/lib-storage`), `paginate*` | 0 public sites; 0 example sites | **Missing**: names are not in the operation table and are not followed | none; would be S3 forms with `support/cloud/aws/s3/` + `rules/calls/aws.json` |

## Ranked gaps

Ranked by observed source frequency, then by whether the area is already named by the
expansion plan. Each gap has one bounded first task and a proof sketch that is more than
the coverage already shown.

1. **Jest/Vitest test blocks (1,867 declarations, 241 files).**  
   **Folders:** `support/typescript/test/vitest/`, `support/typescript/test/jest/`,
   `src/languages/typescript/`, one example under `support/typescript/test/`.
   **First task:** make each `it`/`test` with a literal title and callback a test node
   named by its nested `describe` titles (Vitest first; Jest uses the same shape); attach
   calls in its callback to that test node instead of the file node. `test.skip`,
   `test.todo` without callback, and dynamic titles get no guessed name/handler; non-test
   `it`/`test` functions stay ordinary calls.
   **Proof sketch:** `describe('user', () => { it('saves', () => { svc.save(); }); });`
   gives a test `user > saves` with `CALLS -> Service.save` at the call line, and removes
   those declaration calls from `calls left out`; non-literal title or callback-less
   `test.todo` gives no test node, while existing `spec-file-new-class` helper links stay.

2. **Vite `import.meta.glob` (33 sites, 20 files).**  
   **Folders:** new `support/typescript/build/vite/` (rules + example),
   `src/languages/typescript/modules/` and the route/module resolver.
   **First task:** expand a literal `import.meta.glob('./pattern/*.ts')` against project
   files and add the same `IMPORTS` links an eager static import would; both lazy and
   `{ eager: true }` include the matched files. A variable pattern, a glob outside the
   project, or no matching file gives no link and leaves one open count; `node_modules`,
   `.git` and `import.meta.glob` from another library are excluded.
   **Proof sketch:** `src/router/index.ts` with
   `import.meta.glob('./modules/**/*.ts')` plus `modules/a.ts` and `modules/b.ts` links
   `index.ts -IMPORTS-> a.ts` and `b.ts`; replacing the argument with a variable yields
   no links. Run on `vue-vben-admin` after the change and compare only its new
   glob-originated imports.

3. **Socket.io client connection address (0 public sites; expansion-listed area).**  
   **Folders:** new `support/typescript/web/socket.io/` (library/rules + example),
   `src/systems/values/needs/websocket.blood` and `imports.blood`.
   **First task:** `io('wss://host/chat')` or `io('/chat')` from `socket.io-client` makes
   the same `http:WS:` request as a WebSocket client, with the URL path as address; the
   optional options object adds no guessed address. `io` from another module, a local
   function, a non-literal URL and an unknown host give no link.
   **Proof sketch:** `import { io } from 'socket.io-client'; io('wss://api.example.com/chat');`
   gives `REQUESTS -> http:WS:/chat`; `io('/chat')` gives `http:WS:/chat`; `customIo('/chat')`
   gives none. This is the bounded first step; Socket.io server events and `WebSocketServer`
   offers (`support/typescript/web/ws/`) stay the next gap.

4. **WebSocket server offer path (1 repository example site, 0 public sites).**  
   **Folders:** new `support/typescript/web/ws/` (library/rules + example) and
   `src/systems/values/needs/websocket.blood` (server side).
   **First task:** `new WebSocketServer({ path: '/chat' })` creates
   `endpoint http:WS:/chat`; a connection listener is linked to it when the handler
   function is in the project. A constructor with only `port`, `noServer: true` without a
   literal upgrade path, an unknown path or a server from another module gives no guessed
   endpoint. Keep the existing example's `port: 8080` server as no endpoint.
   **Proof sketch:** `const wss = new WebSocketServer({ path: '/chat' }); wss.on('connection', onChat);`
   gives `endpoint http:WS:/chat` and a route/link to `onChat`; removing `path` gives no
   endpoint, while `new WebSocket('wss://.../chat')` still requests `http:WS:/chat`.

5. **AWS SDK v3 secondary S3 helpers (0 public/example sites).**  
   **Folders:** `support/cloud/aws/s3/` (service metadata/example), hand-written
   `rules/calls/aws.json`, and `src/systems/values/aws/aws_calls.blood`; example in
   `examples/aws-settings/` or a new AWS SDK example.
   **First task:** add the two common higher-level S3 forms: `getSignedUrl(client, new
   GetObjectCommand({ Bucket, Key }))` is a `READS` of the bucket, and
   `new Upload({ client, params: { Bucket, Key, Body } }).done()` from
   `@aws-sdk/lib-storage` is a `WRITES` of the bucket. `paginate*` stays the next gap.
   Unknown bucket, non-S3 command, `Upload` not imported from `@aws-sdk/lib-storage`, and
   a call without `.done()` give no guessed link.
   **Proof sketch:** the two calls with literal bucket `reports` give
   `READS reports` and `WRITES reports`; changing `Bucket` to an unresolved variable gives
   no link, while existing `S3Client.send(new GetObjectCommand(...))` links are unchanged.

**Webpack:** no gap is ranked yet; all seven public project folders and the repository
examples have 0 manifests, 0 configs and 0 imports. Open this area when a public Webpack
project is added to the check, rather than adding a speculative rule now.
