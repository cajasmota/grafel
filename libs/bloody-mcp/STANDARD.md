# bloody-mcp and the MCP standard

The rows below cover every sentence with MUST, MUST NOT, SHOULD or SHOULD NOT that speaks about a server over stdio, from the pages Base protocol, Lifecycle, Transports (stdio), Server/Tools, Utilities (ping, cancellation, progress), and Versioning. The pages were read as text from https://modelcontextprotocol.io/specification for 2026-07-28, 2025-11-25, 2025-06-18, 2025-03-26 and 2024-11-05.

Notes on the sources:

- 2026-07-28 has no separate Lifecycle page; its basic/lifecycle URL returns the Versioning and Compatibility page. 2025-11-25 and older have no separate Versioning page; version negotiation is in Lifecycle.
- The 2026-07-28 Utilities ping page could not be fetched: its URL returns the Key Changes page, which records that ping was removed in 2026-07-28. No 2026-07-28 ping row is guessed.
- Where versions differ, the answer depends on the version agreed. The library serves 2026-07-28 as per-request `_meta` (modern) and older versions with `initialize` (legacy). In particular: resultType is sent only in modern results; ping is answered only in legacy; batching is supported for 2025-03-26; and -32002 is never emitted.
- Status `not offered` is only for a feature a server may leave out, listed next. Status `by the program` means the program that uses the library must do it; the last column names the README.md section. Status `no` rows are listed at the end, worst first.
- The table was written after reading the source files `protocol.blood`, `protocol_tests.blood` and `example/main.blood`.

Features a server may leave out (only these may be `not offered`):
- resources
- prompts
- sampling
- logging
- tasks
- structured content
- progress notifications
- subscriptions
- list_changed notifications
- tool aggregation
- multi-round-trip requests
- server-initiated requests
- server-initiated notifications
- extensions
- custom transports
- distributed tracing
- client-side behavior
- timeouts
- HTTP

| version | sentence, shortened, with its page | status | where in src or test |
|---|---|---|---|
| 2024-11-05..2026-07-28 | All messages MUST follow JSON-RPC 2.0 (Base protocol) | yes | answer |
| 2024-11-05..2025-11-25 | All implementations MUST support the base protocol and lifecycle management (Base protocol, Lifecycle) | yes | answer and legacy handle the lifecycle messages; the program enforces the initialization order (README.md "Lifecycle") |
| 2026-07-28 | All implementations MUST support the base protocol, versioning and the message patterns (Base protocol) | yes | answer handles requests, responses and notifications; modern and legacy version checks and server/discover |
| 2025-03-26 | MCP implementations MAY send JSON-RPC batches but MUST support receiving them (Base protocol) | yes | batch; test "a JSON-RPC batch gets an array of answers and notifications get none" |
| 2024-11-05..2026-07-28 | Requests MUST include a string or integer ID (Base protocol) | yes | valid_id, respond |
| 2025-03-26..2026-07-28 | The request ID MUST NOT be null (Base protocol) | yes | valid_id |
| 2025-03-26..2025-11-25 | The request ID MUST NOT have been previously used by the requestor within the same session (Base protocol) | not offered | server-initiated requests are not offered; the server sends no requests and keeps no session |
| 2026-07-28 | A request ID MUST NOT match another request the sender has not had answered (Base protocol) | not offered | server-initiated requests are not offered; answer receives requests only |
| 2024-11-05..2026-07-28 | Result responses MUST include the same ID as their request (Base protocol) | yes | reply_ok |
| 2024-11-05..2026-07-28 | Result responses MUST include a result field (Base protocol) | yes | reply_ok |
| 2025-03-26..2026-07-28 | A response MUST set a result or an error and MUST NOT set both (Base protocol) | yes | reply_ok, reply_err |
| 2024-11-05..2026-07-28 | Error responses MUST include the same ID except when the request could not be read (Base protocol) | yes | reply_err, null_id |
| 2024-11-05..2026-07-28 | Error responses MUST include an error field with a code and a message (Base protocol) | yes | reply_err, reply_err_data |
| 2024-11-05..2026-07-28 | Error codes MUST be integers (Base protocol) | yes | reply_err, reply_err_data |
| 2026-07-28 | New error codes MUST NOT be allocated in -32000..-32019, new implementations SHOULD NOT use them, and receivers MUST NOT assume their meaning (Base protocol) | yes | reply_err, reply_err_data use only defined codes |
| 2026-07-28 | New error codes SHOULD be allocated outside the JSON-RPC reserved range (Base protocol) | yes | reply_err, reply_err_data use only defined codes |
| 2026-07-28 | A result MUST include a resultType field (Base protocol) | yes | modern_result; legacy versions omit it as agreed by version |
| 2026-07-28 | Supported resultType values MUST come from the core set and advertised extensions (Base protocol) | yes | modern_result emits complete only |
| 2026-07-28 | Implementations MUST NOT emit undefined codes in -32020..-32099 or the retired -32002 and -32042 (Base protocol) | yes | reply_err, reply_err_data |
| 2025-03-26..2026-07-28 | The receiver MUST NOT send a response to a notification (Base protocol) | yes | respond; test "a notifications/cancelled message gets no answer" |
| 2024-11-05..2026-07-28 | Notifications MUST NOT include an ID (Base protocol) | yes | respond; test "a notification with an id is an invalid request" |
| 2026-07-28 | Servers MUST NOT rely on prior requests on the same connection for context (Base protocol) | yes | answer (stateless per call) |
| 2026-07-28 | Servers SHOULD be prepared for requests of multiple tasks, threads or conversations (Base protocol) | yes | answer (stateless per call) |
| 2026-07-28 | Servers SHOULD NOT require a client to reuse one connection or process (Base protocol) | yes | answer (stateless per call) |
| 2026-07-28 | State spanning requests MUST be named by an explicit identifier (Base protocol) | yes | answer keeps no state |
| 2025-03-26..2026-07-28 | Over stdio, authentication SHOULD NOT follow the HTTP authorization specification (Base protocol) | yes | answer does not apply HTTP authorization |
| 2025-11-25..2026-07-28 | Implementations MUST support JSON Schema 2020-12 for schemas without $schema (Base protocol) | yes | check_server verifies each schema is a JSON object; tools_array writes it compactly |
| 2025-11-25..2026-07-28 | Implementations MUST validate schemas by dialect and MUST return an error for an unsupported dialect (Base protocol) | by the program | README.md "Schemas" |
| 2025-11-25..2026-07-28 | Schemas MUST be valid in their declared or default dialect (Base protocol) | by the program | README.md "Schemas" |
| 2026-07-28 | Implementations MUST NOT fetch network $ref values; opt-in fetch MUST be off by default and SHOULD restrict hosts (Base protocol) | yes | tools_array never dereferences $ref; the program must not fetch it (README.md "Schemas") |
| 2026-07-28 | Schemas with unresolved external $ref SHOULD be rejected (Base protocol) | by the program | README.md "Schemas" |
| 2026-07-28 | Implementations SHOULD bound schema validation work (Base protocol) | by the program | README.md "Schemas" |
| 2026-07-28 | Required _meta fields MUST be on every request (Base protocol, Server/Tools) | yes | respond, modern; tests "a modern request with capabilities..." and "a modern request protocol version..." |
| 2026-07-28 | A request missing a required field MUST be rejected with -32602 (Base protocol) | yes | modern; test "a modern request with capabilities but no protocol version is -32602" |
| 2026-07-28 | A server MUST NOT rely on a client capability the client did not declare; a missing required capability MUST return -32021 with requiredCapabilities (Base protocol) | yes | call_tool checks Tool.needs_capability against _meta clientCapabilities and answers -32021; test "a tool that needs a client capability answers -32021 with what is missing" |
| 2026-07-28 | Servers SHOULD include io.modelcontextprotocol/serverInfo in every result _meta (Base protocol) | yes | modern_result |
| 2026-07-28 | Implementations SHOULD NOT use clientInfo or serverInfo to change behavior or for security decisions (Base protocol) | yes | answer ignores both |
| 2026-07-28 | On subscriptions/listen notifications the server MUST include subscriptionId in _meta (Base protocol) | not offered | subscriptions are not offered |
| 2025-06-18..2026-07-28 | Implementations MUST NOT assume meanings for reserved _meta keys (Base protocol) | yes | modern reads protocolVersion and clientCapabilities as defined |
| 2025-06-18..2026-07-28 | A specified _meta key prefix MUST be dot-separated labels, a slash, and labels MUST start with a letter (Base protocol) | yes | modern uses the fixed reserved io.modelcontextprotocol/ keys |
| 2025-11-25..2026-07-28 | Implementations SHOULD use reverse DNS notation for _meta key prefixes (Base protocol) | yes | modern uses io.modelcontextprotocol/ keys |
| 2025-06-18..2026-07-28 | Unless empty, a _meta key name MUST begin and end with an alphanumeric character (Base protocol) | yes | modern uses the fixed reserved keys |
| 2026-07-28 | When present, traceparent, tracestate and baggage values MUST follow W3C Trace Context and W3C Baggage formats (Base protocol) | not offered | distributed tracing is not offered; answer does not read trace metadata |
| 2026-07-28 | An unsupported requested protocol version MUST get UnsupportedProtocolVersionError listing supported versions (Versioning) | yes | modern, reply_err_data; listed versions are only those that work in _meta |
| 2026-07-28 | Servers MUST implement server/discover (Versioning) | yes | modern |
| 2026-07-28 | Extension identifiers MUST follow the _meta key naming rules with a prefix (Versioning) | not offered | extensions are not offered |
| 2026-07-28 | A party supporting an extension the other lacks MUST revert to core behavior or reject the request (Versioning) | yes | modern supports no extensions and serves core only |
| 2026-07-28 | Extensions SHOULD document their fallback behavior (Versioning) | not offered | extensions are not offered |
| 2026-07-28 | A server supporting only modern versions SHOULD name its versions in an error to initialize (Versioning) | yes | legacy answers dual-era initialize with a supported legacy version |
| 2024-11-05..2025-11-25 | The initialization phase MUST be the first interaction between client and server (Lifecycle) | by the program | README.md "Lifecycle" |
| 2024-11-05..2025-11-25 | Implementations SHOULD be prepared to handle protocol version mismatch, failed capability negotiation and timeouts (Lifecycle) | yes | pick_legacy, modern reject mismatches; no capability is required; no outgoing timeout |
| 2024-11-05..2025-11-25 | The server MUST respond to initialize with its capabilities and information (Lifecycle) | yes | legacy |
| 2024-11-05..2025-11-25 | After initialization the client MUST send notifications/initialized (Lifecycle) | yes | respond ignores that notification and sends no answer |
| 2024-11-05..2025-11-25 | The server SHOULD NOT send requests other than pings and logging before initialized (Lifecycle) | yes | answer sends no requests |
| 2024-11-05..2025-11-25 | If the server supports the requested protocol version it MUST respond with that version (Lifecycle) | yes | pick_legacy |
| 2024-11-05..2025-11-25 | Otherwise the server MUST respond with another version it supports (Lifecycle) | yes | pick_legacy |
| 2024-11-05..2025-11-25 | The chosen version SHOULD be the latest version the server supports (Lifecycle) | yes | pick_legacy, legacy_default (2025-11-25) |
| 2024-11-05, 2025-03-26 | Both parties SHOULD respect the negotiated version and only use negotiated capabilities (Lifecycle) | yes | pick_legacy, legacy, modern |
| 2025-06-18..2025-11-25 | Both parties MUST respect the negotiated version and only use negotiated capabilities (Lifecycle) | yes | pick_legacy, legacy, modern |
| 2025-03-26 | The initialize request MUST NOT be part of a JSON-RPC batch (Lifecycle) | yes | respond; test "initialize must not be part of a JSON-RPC batch" |
| 2025-03-26..2026-07-28 | JSON-RPC messages MUST be UTF-8 encoded (Transports: stdio) | yes | answer, finish, esc |
| 2024-11-05..2026-07-28 | Messages are newline-delimited and MUST NOT contain embedded newlines (Transports: stdio) | yes | answer reads one message; esc escapes control characters; put_schema compacts schemas; test "a tool schema with line breaks is answered on one line" |
| 2024-11-05..2026-07-28 | The server MUST NOT write anything to stdout that is not a valid MCP message (Transports: stdio) | yes | answer returns a valid response or None; example/main.blood writes it |
| 2026-07-28 | The server MUST NOT write JSON-RPC requests to stdout (Transports: stdio) | yes | answer emits responses only |
| 2024-11-05..2025-11-25 | Clients SHOULD support stdio whenever possible (Transports: stdio) | not offered | client-side behavior is not offered; this is a server library |
| 2024-11-05..2025-11-25 | Custom transports MUST preserve the JSON-RPC message format and lifecycle (Transports: stdio) | yes | answer handles one complete message |
| 2026-07-28 | Custom transports MUST preserve messages, patterns and per-request metadata and SHOULD document their framing (Transports: stdio) | not offered | custom transports are not offered |
| 2024-11-05..2026-07-28 | For stdio the client SHOULD initiate shutdown by closing the server input (Lifecycle, Transports: stdio) | not offered | client-side behavior is not offered; the server library has no process loop |
| 2024-11-05..2026-07-28 | Servers SHOULD exit promptly when standard input closes or reads return EOF (Transports: stdio) | no | no process or transport loop in the library |
| 2026-07-28 | Servers SHOULD stop work on a cancelled request as soon as practical (Transports: stdio) | no | answer is synchronous; cancellation needs async work (>20 lines) |
| 2026-07-28 | Servers MUST NOT send further messages for a cancelled request (Transports: stdio) | yes | answer sends one response per request and no notifications |
| 2024-11-05..2026-07-28 | Servers that support tools MUST declare the tools capability (Server/Tools) | yes | legacy, modern, modern_result |
| 2026-07-28 | Servers declaring tools MUST answer tools/list with the current set, which MUST NOT vary per connection or as a side effect of other requests (Server/Tools) | yes | tools_array |
| 2026-07-28 | Servers SHOULD return tools in a deterministic order (Server/Tools) | yes | tools_array keeps Server.tools order |
| 2024-11-05..2025-11-25 | When the list changes, servers that declared listChanged SHOULD send notifications/tools/list_changed (Server/Tools) | not offered | list_changed notifications are not offered; listChanged is not declared |
| 2026-07-28 | With listChanged, changed tools SHOULD be sent on a subscriptions/listen stream (Server/Tools) | not offered | subscriptions are not offered |
| 2025-11-25..2026-07-28 | A tool inputSchema MUST be a valid JSON Schema object and not null (Server/Tools) | yes | check_server checks it is a JSON object and not null; tools_array writes it compactly |
| 2025-11-25..2026-07-28 | Tool names SHOULD be 1 to 128 characters (Server/Tools) | no | Server.tools names are not validated |
| 2025-11-25..2026-07-28 | Tool names SHOULD be treated as case-sensitive (Server/Tools) | yes | call_tool compares names exactly |
| 2025-11-25..2026-07-28 | Tool names SHOULD use only ASCII letters, digits, underscore, hyphen and dot (Server/Tools) | no | Server.tools names are not validated |
| 2025-11-25..2026-07-28 | Tool names SHOULD NOT contain spaces, commas or other special characters (Server/Tools) | no | Server.tools names are not validated |
| 2025-11-25..2026-07-28 | Tool names SHOULD be unique within a server (Server/Tools) | no | duplicate names are not rejected |
| 2026-07-28 | The server name in serverInfo SHOULD NOT be relied on to disambiguate aggregated tools (Server/Tools) | not offered | tool aggregation is not offered |
| 2026-07-28 | Tool definitions with x-mcp-header values MUST meet the token, uniqueness, primitive-type and reachability rules (Server/Tools, HTTP only) | not offered | stdio may ignore x-mcp-header; HTTP is not offered |
| 2026-07-28 | Server developers SHOULD NOT mark sensitive parameters with x-mcp-header (Server/Tools, HTTP only) | not offered | HTTP is not offered |
| 2026-07-28 | The JSON-RPC id MUST differ between an input-required request and its retry (Server/Tools) | not offered | multi-round-trip requests are not offered |
| 2025-06-18..2026-07-28 | Servers that use embedded resources SHOULD implement the resources capability (Server/Tools) | not offered | resources are not offered |
| 2025-06-18..2026-07-28 | A tool returning structured content SHOULD also return serialized JSON in a text content block (Server/Tools) | not offered | structured content is not offered; ToolOut returns text only |
| 2025-06-18..2026-07-28 | If an outputSchema is provided, servers MUST return structured results conforming to it (Server/Tools) | not offered | structured content and output schemas are not offered |
| 2024-11-05..2026-07-28 | Servers MUST: validate all tool inputs, implement access controls, rate limit invocations and sanitize outputs (Server/Tools security) | by the program | README.md "Tool inputs and safety" |
| 2024-11-05..2025-11-25 | The receiver of ping MUST respond promptly with an empty response (Utilities: ping) | yes | legacy (returns {}) |
| 2024-11-05..2025-11-25 | Implementations SHOULD periodically issue pings to detect connection health (Utilities: ping) | not offered | server-initiated requests are not offered; server sends no pings |
| 2024-11-05..2025-11-25 | The frequency of pings SHOULD be configurable (Utilities: ping) | not offered | server-initiated requests are not offered; server sends no pings |
| 2024-11-05..2025-11-25 | Ping timeouts SHOULD be appropriate for the network and excessive pinging SHOULD be avoided (Utilities: ping) | not offered | server-initiated requests are not offered; server sends no pings |
| 2024-11-05..2025-11-25 | Timeouts SHOULD be treated as connection failures and ping failures SHOULD be logged (Utilities: ping) | not offered | timeouts and logging are not offered; no transport timeouts or logging in the library |
| 2024-11-05..2026-07-28 | Cancellation notifications MUST only reference in-progress requests issued earlier in the same direction (Utilities: cancellation) | not offered | server-initiated notifications are not offered; server sends no cancellation notifications |
| 2024-11-05..2025-11-25 | The initialize request MUST NOT be cancelled by clients (Utilities: cancellation) | yes | answer ignores cancellation notifications and still answers initialize |
| 2025-11-25 | Task-augmented requests MUST use tasks/cancel instead of notifications/cancelled (Utilities: cancellation) | not offered | tasks are not offered |
| 2024-11-05..2026-07-28 | Both parties MUST handle cancellation race conditions gracefully (Utilities: cancellation) | yes | answer ignores cancellation notifications and does not crash |
| 2024-11-05..2026-07-28 | Receivers of cancellation SHOULD stop processing the cancelled request (Utilities: cancellation) | no | answer is synchronous; no cancellation tracking |
| 2024-11-05..2026-07-28 | Receivers of cancellation SHOULD free associated resources (Utilities: cancellation) | no | no request lifecycle state is kept |
| 2024-11-05..2026-07-28 | Receivers of cancellation SHOULD not send a response for the cancelled request (Utilities: cancellation) | no | answer has no cancellation state; only the notification gets no answer |
| 2024-11-05..2026-07-28 | Both parties SHOULD log cancellation reasons (Utilities: cancellation) | no | no logging in the library |
| 2024-11-05..2026-07-28 | Application UIs SHOULD indicate when cancellation is requested (Utilities: cancellation) | no | no UI in the library |
| 2024-11-05..2026-07-28 | Invalid cancellation notifications SHOULD be ignored (Utilities: cancellation) | yes | respond returns None for notifications/cancelled |
| 2026-07-28 | A server MUST send notifications/cancelled referencing a subscriptions/listen request when it tears down that stream (Utilities: cancellation) | not offered | subscriptions are not offered |
| 2026-07-28 | Servers MUST NOT send notifications/cancelled for any other purpose (Utilities: cancellation) | yes | answer sends no notifications |
| 2026-07-28 | Over stdio the client MUST send notifications/cancelled referencing the request ID to cancel (Utilities: cancellation, Transports: stdio) | not offered | client-side behavior is not offered; the server receives and ignores the cancellation notification |
| 2024-11-05 | Implementations SHOULD implement appropriate timeouts for all requests (Lifecycle) | not offered | timeouts are not offered; server sends no requests |
| 2025-03-26..2026-07-28 | Implementations SHOULD establish timeouts for sent requests; the sender SHOULD cancel and stop waiting after a timeout (Utilities: cancellation, Lifecycle) | not offered | timeouts are not offered; server sends no requests |
| 2025-03-26..2026-07-28 | SDKs and middleware SHOULD allow per-request timeouts and SHOULD enforce a maximum timeout (Utilities: cancellation, Lifecycle) | not offered | timeouts are not offered; no outgoing requests or timeout layer |
| 2024-11-05..2026-07-28 | Progress tokens MUST be a string or integer and MUST be unique across active requests (Utilities: progress) | not offered | progress notifications are not offered |
| 2024-11-05..2026-07-28 | The progress value MUST increase with each notification (Utilities: progress) | not offered | progress notifications are not offered |
| 2025-03-26..2026-07-28 | The progress message SHOULD be human readable (Utilities: progress) | not offered | progress notifications are not offered |
| 2024-11-05..2026-07-28 | Progress notifications MUST only reference tokens of in-progress requests (Utilities: progress) | not offered | progress notifications are not offered |
| 2024-11-05..2026-07-28 | Senders and receivers SHOULD track active progress tokens and SHOULD rate-limit notifications (Utilities: progress) | not offered | progress notifications are not offered |
| 2024-11-05..2026-07-28 | Progress notifications MUST stop after completion (Utilities: progress) | not offered | progress notifications are not offered |
| 2025-11-25 | Task progress MUST keep the original token and MUST stop at a terminal task status (Utilities: progress) | not offered | tasks and progress notifications are not offered |

## What is no, worst first

- 2024-11-05..2026-07-28, Servers SHOULD exit promptly when standard input closes or reads return EOF (Transports: stdio) (no process or transport loop in the library).
- 2026-07-28, Servers SHOULD stop work on a cancelled request as soon as practical (Transports: stdio) (answer is synchronous; cancellation needs async work (>20 lines)).
- 2025-11-25..2026-07-28, Tool names SHOULD be 1 to 128 characters (Server/Tools) (Server.tools names are not validated).
- 2025-11-25..2026-07-28, Tool names SHOULD use only ASCII letters, digits, underscore, hyphen and dot (Server/Tools) (Server.tools names are not validated).
- 2025-11-25..2026-07-28, Tool names SHOULD NOT contain spaces, commas or other special characters (Server/Tools) (Server.tools names are not validated).
- 2025-11-25..2026-07-28, Tool names SHOULD be unique within a server (Server/Tools) (duplicate names are not rejected).
- 2024-11-05..2026-07-28, Receivers of cancellation SHOULD stop processing the cancelled request (Utilities: cancellation) (answer is synchronous; no cancellation tracking).
- 2024-11-05..2026-07-28, Receivers of cancellation SHOULD free associated resources (Utilities: cancellation) (no request lifecycle state is kept).
- 2024-11-05..2026-07-28, Receivers of cancellation SHOULD not send a response for the cancelled request (Utilities: cancellation) (answer has no cancellation state; only the notification gets no answer).
- 2024-11-05..2026-07-28, Both parties SHOULD log cancellation reasons (Utilities: cancellation) (no logging in the library).
- 2024-11-05..2026-07-28, Application UIs SHOULD indicate when cancellation is requested (Utilities: cancellation) (no UI in the library).
