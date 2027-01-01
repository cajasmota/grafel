# Depth check: TypeScript tooling — GraphQL/Apollo, WebSocket, AWS SDK v3, Vite/Webpack, Jest/Vitest

Checked 2026-12-31. This is a bounded inventory, not an implementation task.

Counts come from a text scan of the nine public corpus checkouts that contain TypeScript/JavaScript
sources: 4,471 `.ts`, `.tsx`, `.js`, `.jsx`, `.vue`, `.mjs` and `.cjs` files, excluding `.git`,
dependencies and lockfiles. Counts are occurrence/file counts from ripgrep, not AST counts; a
"hit" can be a comment or a string, so the first task for each gap starts by confirming the
form on the real repository. First-party `examples/` and `support/` counts are shown separately
where they prove current coverage. No repository names or paths are recorded here.

## Counts

### GraphQL / Apollo

| Form | Public corpus | First-party fixtures | Current coverage |
|---|---:|---:|---|
| Direct `graphql` / `@apollo/*` package dependencies | 0 package manifests | 0 | None |
| Apollo client (`ApolloClient`, `gql`, `useQuery`/`useMutation`) | 0 files | 0 | None |
| GraphQL over HTTP (`fetch` to `.../graphql.json`, `POST` with `query`/`variables`) | 1 helper in 3 files; 1 `/* GraphQL */` operation literal | 0 | Generic TS parses the `fetch` and helper calls; no GraphQL operation node/link |
| `.graphql` / `.gql` schema or operation files | 0 files | 0 | None |

Current support folder: **none**. `support/typescript/language/` covers ordinary TypeScript
functions/imports/calls only. The intended `support/api/graphql/` folder does not exist. The
observed real form is one GraphQL HTTP endpoint helper; Apollo itself did not occur in this
sample.

### WebSocket

| Form | Public corpus | First-party fixtures | Current coverage |
|---|---:|---:|---|
| `new WebSocket(url, ...)` | 0 literal calls | 5 call files in `examples/websocket` | Covered by `src/systems/values/needs/websocket.blood` + `examples/websocket` |
| `new ReconnectingWebSocket(url)` | 0 | 1 | Covered by the same example/code |
| `import WebSocket from "ws"` / `new WebSocketServer(...)` | 0 imports; 0 server calls | 1 import file; server call is a deliberate no-request lookalike | Covered by the same example/code (`WebSocketServer` ignored) |
| `globalThis.WebSocket` passed as an implementation option | 1 hit in 1 file | 0 | **Not covered** (no request node) |
| Socket.IO (`io()`, `.on`, `.emit`, server `Server`) | 0 source hits; 0 Socket.IO dependencies | 0 | **Not covered** |
| WebSocket message handlers (`.onmessage`, `socket.send`) | 0 source hits | 1 `socket.onmessage` line | **Not covered** (only the client URL request is modeled) |
| Django Channels server routes/consumers | 0 TS files | `examples/websocket/server` | Covered by `support/python/django/channels/` |

Current support folder: **no TypeScript/WebSocket folder**; client behavior lives in
`src/systems/values/needs/websocket.blood` with `examples/websocket/`. Server-side Python coverage
is `support/python/django/channels/`. One public manifest depends on `ws`, but no direct `ws`
source import was found in this sample.

### AWS SDK v3

| Form | Public corpus | First-party TypeScript fixtures | Current coverage |
|---|---:|---:|---|
| `@aws-sdk/*` dependencies or imports | 0 manifests; 0 files | 16 files under `examples/` | Covered by service rules + value evaluation |
| `new S3Client/SQSClient/SNSClient/EventBridgeClient/SFNClient/CognitoIdentityProviderClient/DynamoDBClient(...)` | 0 | 21 client constructions | Covered |
| `client.send(new XCommand({...}))` (inline command) | 0 | 22 inline sends; 23 command constructions total | Covered for S3, SQS, SNS, DynamoDB, EventBridge, Step Functions, Cognito fixtures |
| Local command variable (`const command = new GetObjectCommand(...); client.send(command)`) | 0 | 1 | Covered; link line is the command line |
| `DynamoDBDocumentClient.from(new DynamoDBClient(...))` with `send(new GetCommand(...))` or `.get(...)` | 0 | 0 | Covered by `rules/calls/aws.json` (`aliases`, `document_client`); no fixture |
| Helper-returned command / presigner / paginator | 0 | 0 | **Not covered** (not observed; no fixture) |

Current support folder: **`support/cloud/aws/<service>/`** for the service names (`s3`, `sqs`,
`sns`, `dynamodb`, `cognito`, `events`, `stepfunctions`, and others), applied with the
hand-written `rules/calls/aws.json` and `src/systems/values/aws/aws_calls.blood`. There is no
TypeScript-only AWS folder. Public-corpus frequency is zero; the first-party fixtures prove the
inline/local-variable send forms already work.

### Vite / Webpack

| Form | Public corpus | First-party fixtures | Current coverage |
|---|---:|---:|---|
| `vite.config.*` files | 9 | 0 | Generic TS reads the file/imports/calls only; no build-config model |
| `vitest.config.*` files importing `vite` | 3 | 0 | Same; generic TS only |
| `vite` / `@vitejs/*` / `vite-plugin-*` package entries | 19 | 0 | Generic import/call extraction only |
| `import.meta.env` reads | 79 hits in 43 files | `examples/env-files/` | Covered as `.env` settings via `src/systems/values/eval/names.blood` + env-files behavior |
| `import.meta.glob(literal, ...)` | 33 hits in 20 files | 0 | **Not covered** (no links to matching modules) |
| Static `resolve.alias` maps in Vite config | 2 config files | 0 | **Not covered** (aliases are plain object text) |
| `webpack.config.*` / `webpack` package dependency | 0 configs; 0 dependencies | 0 | None |
| Webpack config hook / plugin call (`webpack: (config, { webpack }) => new webpack.IgnorePlugin(...)`) | 1 file (one Next.js config hook); 1 lint-string mention | 0 | **Not covered** as build config; generic call extraction sees the function/call |

Current support folder: **none** for Vite or Webpack. `support/typescript/language/` covers ordinary
TypeScript/JavaScript parsing; Vite env settings are covered by the shared env/settings code and
`examples/env-files/`, but Vite/Webpack config semantics (`glob`, aliases, plugins, entries) are not.

### Jest / Vitest

| Form | Public corpus | First-party fixtures | Current coverage |
|---|---:|---:|---|
| Test files (`*.test.*`, `*.spec.*`, `__tests__`) | 273 unique files (265 suffix matches + 112 `__tests__` files) | Several test examples | Generic TS parsing; no test classification/model |
| `jest.config.*` / `vitest.config.*` files | 3 Jest configs; 3 Vitest configs | 0 | Generic TS parsing only |
| `vitest` / `jest` / `ts-jest` manifests or scripts | 4 manifests declare Vitest; 1 declares Jest + `ts-jest`; 1 package script runs Jest | 0 | None |
| `describe` / `it` / `test` declarations | 903 `describe(`; 1,753 `it(`/`test(` matches | 1 spec example (`describe`) | **Not covered** as suites/cases |
| Assertions (`expect`) | 3,473 `expect(` matches | 0 | **Not covered** as assertions (ordinary external call at most) |
| Mocks (`vi.mock/fn/spyOn...`, `jest.mock/fn/spyOn...`) | 678 `vi.*`; 1 `jest.*` | 0 | **Not covered**; only `jest.Mocked` is recognized as a type in `src/languages/typescript/link/link_types.blood` |
| Hooks (`beforeEach`, `afterEach`, `beforeAll`, `afterAll`) | 190 matches | 0 | Generic call extraction only |

Current support folder: **none**. `support/typescript/language/` extracts imports/functions/calls
from test files like any other TypeScript file. There is no `support/typescript/test/` tree and no
test suite, case, assertion, or mock model.

## Ranked gaps

Ranked by observed frequency first, then by breadth of affected graph. Each item is one bounded
task candidate with a proof sketch; a real-repository check is required before an implementation
task is opened.

1. **Jest/Vitest test inventory (highest frequency: 273 files, 1,753 cases, 903 suites, 3,473 assertions).**
   Add a rules-backed test inventory for literal `describe`/`it`/`test` calls and `.test`/`.spec`
   files, keeping existing callback `CALLS` and recording `expect` calls as assertions. Folders:
   `support/typescript/test/jest/`, `support/typescript/test/vitest/`, examples beside each.
   Proof sketch: `foo.test.ts` with `describe('Foo', () => it('calls', () => fn()))` yields suite
   `Foo`, case `calls`, and a case→`fn` link; lookalike local `function test(){}` is not a case;
   edit test compares fresh vs edit graph; re-run one public repository and check every case/link.

2. **Vite `import.meta.glob` expansion (33 hits in 20 files).**
   Resolve a literal glob argument to project files and emit the same module link as a static import;
   ignore comments, dynamic patterns, and unmatched globs. Folders: `support/typescript/build/vite/`,
   `src/languages/typescript/link/`, example. Proof sketch: fixture
   `import.meta.glob('./modules/**/*.ts')` links both matching modules but not a commented glob or
   `import.meta.glob(name)`; edit test proves fresh = edited graph; check route/locale globs in a real
   repository.

3. **Vitest/Jest mock links (678 `vi.*` + 1 `jest.*` calls).**
   Link `vi.mock('./client')` / `jest.mock('./client')` to the resolved module and record factory
   calls (`vi.fn`/`jest.fn`) without treating them as project functions. Folders:
   `support/typescript/test/vitest/`, `support/typescript/test/jest/`, examples. Proof sketch:
   fixture mocks a real sibling module, while a local `mock('./client')` lookalike gets no link;
   missing/unresolved targets stay unresolved; edit test; re-run public repository and inspect all
   mock links.

4. **Vite/Webpack static alias resolution (2 Vite config alias blocks; 0 Webpack alias configs observed).**
   Read static string alias maps from `resolve.alias` and resolve imports through them before marking
   an import external; leave dynamic/non-string maps unresolved. Folders:
   `support/typescript/build/vite/`, `support/typescript/build/webpack/`,
   `src/languages/typescript/link/`, examples. Proof sketch: `@/lib/x` resolves to `lib/x.ts`
   with exact and prefix aliases; `alias: makeAlias()` and a local `@/lib` path without a match
   stay unresolved; edit test; re-run the two public alias configs.

5. **WebSocket `globalThis.WebSocket` as an implementation value (1 public hit, 0 fixtures).**
   When `implementation: globalThis.WebSocket` is passed to a streaming client factory, emit the
   normal `WS` request for a known URL; a bare `globalThis.WebSocket` value or another
   implementation emits nothing. Folders: `src/systems/values/needs/websocket.blood`,
   `examples/websocket/`, TypeScript value/eval code if needed. Proof sketch: fixture with
   `createStreamingAPIClient({ streamingApiUrl: 'wss://host/ws', implementation: globalThis.WebSocket })`
   yields one `http:WS:/ws` request; lookalikes (`implementation: EventSource`, unknown URL) yield
   none; edit test; check the one public hit.

6. **GraphQL-over-HTTP operation call (1 public helper, 1 query literal, 0 Apollo).**
   Recognize the observed `fetch('.../graphql.json', { method: 'POST', body: JSON.stringify({ query, variables }) })`
   form as a GraphQL operation tied to the HTTP request, keeping the endpoint address. Folders:
   `support/api/graphql/` (new standard folder), `src/systems/values/` fetch/name path, example.
   Proof sketch: fixture helper with the literal endpoint and a query string produces one
   `http:POST:<address>` request plus one GraphQL operation fact; GET `fetch` and a non-GraphQL
   endpoint are lookalikes; edit test; re-run the public helper and check its single call.

7. **Socket.IO client/server forms (0 observed; ecosystem gap, implement only after a real hit).**
   First bounded slice: client `import { io } from 'socket.io-client'` / `io(url, ...)` requests
   `http:WS:<address>`, and record `.emit`/`.on` event names as message facts; server `Server`
   construction and rooms come later. Folders: `support/typescript/messaging/socket-io/` (or the
   matching import-owned folder), `src/systems/values/needs/websocket.blood`, example. Proof sketch:
   fixture `io('wss://host/ns')` yields `http:WS:/ns` and `on('note', fn)` a fact; a local
   `function io(){}` lookalike yields no request; edit test; find a real repository with Socket.IO
   first and list every link.

8. **Webpack build-config hook/plugin calls (1 public Next.js config hook).**
   Classify a `webpack(config, { webpack })` config callback and its plugin constructor calls
   (`new webpack.IgnorePlugin(...)`) as build-config facts/calls, without inventing endpoints.
   Folders: `support/typescript/build/webpack/`, `examples/`; `src/languages/typescript/link/` only
   if call targets need a config owner. Proof sketch: fixture config hook yields one build-config
   function and one plugin call; a plain object method named `webpack` is a lookalike; edit test;
   re-run the public config and inspect the one hook.

9. **AWS SDK v3 helper-returned commands (0 public, 0 fixture hits).**
   Extend resolution so `client.send(makeCommand())` resolves a local helper returning `new XCommand(...)` in `src/systems/values/aws/aws_calls.blood` (and `rules/calls/aws.json` if an alias is missing); add an edit test in `examples/aws-settings/`.
   Proof: `GetObjectCommand({ Bucket: process.env.BUCKET })` via `s3.send(cmd)` yields one S3 read; a non-command helper yields none; rank only after a real repository shows the form.

10. **Apollo client documents/hooks (0 observed).**
    Add `@apollo/client` support for `gql` tagged templates and `useQuery`/`useMutation` calls:
    record the operation name/document and link the hook call to the GraphQL operation; local
    `useQuery`/`gql` lookalikes must not link. Folders: `support/typescript/web/apollo/`,
    `support/api/graphql/` for shared GraphQL document facts, example. Proof sketch: fixture imports
    `gql` and `useQuery` from `@apollo/client`, declares `const Q = gql\`query Notes { notes }\``
    and calls `useQuery(Q)`, yielding one operation node and one link; shadowed local `useQuery`
    yields only a project call; edit test; real repository check required because public frequency
    here is zero.

11. **WebSocket message handlers/sends (1 fixture `socket.onmessage`, 0 public hits).**
    Record `socket.send(...)`, `socket.onmessage = fn` and `.addEventListener('message', fn)` as
    WebSocket message facts/handlers, so a request address also has its client message path.
    Folders: `examples/websocket/`, `src/systems/values/needs/websocket.blood`, TypeScript
    extraction if event properties need a fact. Proof sketch: fixture adds `socket.send('ping')`
    and a named `onmessage` callback, producing one send and one handler; an event property on a
    non-WebSocket object is a lookalike; edit test; check a real client before implementing.

## Limits

The public sample contained no direct Apollo dependency/client, no Socket.IO, no literal TypeScript
WebSocket client, and no `@aws-sdk/*` dependency; their zero counts above are sample limits, not
proof of universal absence. Text counts include comments/strings, and current coverage was checked
against existing first-party examples and the support tree, not a new index run of every corpus.
