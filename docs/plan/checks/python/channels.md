# Check: Django Channels consumers, routing and layers

Checked 2026-12-31. Current support folder: `support/python/django/channels/`
(`about.yaml`, `rules.yaml`, `library.yaml`, `example/`), with the engine in
`src/languages/python/channels.blood` and generated `rules/python/django-channels.json`.

## Scope and limits

No local corpus contains a Django Channels project and no network was used. The counts
below are exact frequencies in the two shipped fixtures:
`support/python/django/channels/example/` and `examples/websocket/server/`.
Real-project frequency is **not known**; it must be counted on a public Channels project
before the ranking is treated as a use ranking. A temporary local probe (not a repo
change) confirmed the routing behavior through `ProtocolTypeRouter` and
`AuthMiddlewareStack`, confirmed that an imported event-type constant already produces
`MAY_CALL` links, and confirmed the missing form `ChannelLayer.send` noted below.

## Commands used

```sh
C=support/python/django/channels/example/notes
W=examples/websocket/server/notes
grep -c 'class .*Consumer(' $C/consumers.py                    # 3
grep -c 'class .*Consumer(' $W/consumers.py                    # 2
grep -cE 'def (connect|receive|receive_json|disconnect)\(' $C/consumers.py  # 6
grep -cE 'def (connect|receive|receive_json|disconnect)\(' $W/consumers.py  # 4
grep -rhoE '\b(re_)?path\(' $C/*.py | sort | uniq -c          # 5 path, 2 re_path
grep -rhoE '\b(re_)?path\(' $W/routing.py | sort | uniq -c     # 1 path, 1 re_path
grep -rh '^endpoint ' support/python/django/channels/example/expected/graph.txt | wc -l  # 6
grep -rh '^endpoint ' examples/websocket/expected/graph.txt | wc -l                       # 3 (2 routed + fallback)
grep -c '\-MAY_CALL->' support/python/django/channels/example/expected/graph.txt          # 8
grep -rho 'group_send' $C/*.py | wc -l                         # 6
grep -rho 'get_channel_layer(' $C/*.py | wc -l                 # 5
grep -rho 'async_to_sync(' $C/*.py | wc -l                     # 4
```

## Counts

### Consumers

| Form (source writing) | Frequency (shipped fixtures) | Current coverage | Support folder |
|---|---:|---|---|
| `class C(AsyncWebsocketConsumer)` | 5 (3 support + 2 websocket example) | Covered: `EXTENDS`, lifecycle `IMPLEMENTS`, group-message `MAY_CALL` | `support/python/django/channels/` (`rules.yaml`, `library.yaml`) |
| `WebsocketConsumer`, `AsyncJsonWebsocketConsumer`, `JsonWebsocketConsumer` base | 0 in fixtures | Covered by rule `channels-consumer` and library entries; no example line | `support/python/django/channels/rules.yaml`, `library.yaml` |
| Lifecycle methods `connect`, `receive`, `receive_json`, `disconnect` | 10 (6 + 4) | Covered: each method gets route `IMPLEMENTS` | `support/python/django/channels/rules.yaml` (`channels-lifecycle`), `src/languages/python/channels.blood` |
| Consumer call to library methods `accept`, `close`, `send` | 6 support calls + 3 example calls | Covered: external `CALLS` through `library.yaml` | `support/python/django/channels/library.yaml` |
| Custom message handler `note_added` | 2 support methods | Partial: receives `MAY_CALL` from known `group_send` senders; no route `IMPLEMENTS` | `support/python/django/channels/`, `src/languages/python/channels.blood` |
| Custom consumer base `channels.consumer.AsyncConsumer` | 0 in fixtures | Missing: not in the rule implements list or library | `support/python/django/channels/` |

### Routing

| Form (source writing) | Frequency (shipped fixtures) | Current coverage | Support folder |
|---|---:|---|---|
| `path("...", Consumer.as_asgi())` (including `<str:name>` converters) | 6 (5 + 1) | Covered: `{name}` normalization, route + lifecycle `IMPLEMENTS` | `support/python/django/channels/rules.yaml` (`channels-asgi`), `src/languages/python/channels.blood` |
| `re_path(r"...", Consumer.as_asgi())` | 2 (1 + 1; the other support `re_path` is `include` below) | Covered: regex path normalization | `support/python/django/channels/`, `src/languages/python/channels.blood` |
| `websocket_urlpatterns` module field and field concatenation (`a + b`) | 4 route-list fields (`routing.py`, `extra_routing.py`, `notes_routes`, `room_routes`) | Covered: list expansion, aliases, concatenation | `support/python/django/channels/example/notes/routing.py`, `extra_routing.py`, `app_routing.py` |
| `include("module")` | 1 support | Covered: expands target's `websocket_urlpatterns` | `support/python/django/channels/rules.yaml`, `src/languages/python/channels.blood` |
| `URLRouter([...])` / `URLRouter(routes)` | 1 support | Covered: root router walk | `support/python/django/channels/library.yaml`, `src/languages/python/channels.blood` |
| `ProtocolTypeRouter({...})` wrapping `URLRouter` (with `AuthMiddlewareStack`) | 0 in fixtures; 1 local probe | Works by recursive root search; no shipped example line or edge case | `support/python/django/channels/library.yaml`, `src/languages/python/channels.blood` |
| Route endpoints with `ROUTES_TO` consumer | 6 support + 2 websocket example | Covered; fallback endpoint without handler is not counted as routed | `support/python/django/channels/example/expected/graph.txt` |

### Layers and messages

| Form (source writing) | Frequency (shipped fixtures) | Current coverage | Support folder |
|---|---:|---|---|
| `get_channel_layer()` returning `ChannelLayer` | 5 support | Covered: library return type; external `CALLS` | `support/python/django/channels/library.yaml` (`channels.layers`) |
| Consumer field `self.channel_layer` | 1 support | Covered: `.channel_layer` typed as `ChannelLayer` | `support/python/django/channels/library.yaml` |
| `layer.group_send(group, {"type": "note.added"})` | 6 call sites support | Covered: 4 senders resolve to 8 `MAY_CALL` links (2 consumers each) | `support/python/django/channels/rules.yaml` (`channels-group-send`), `src/languages/python/channels.blood` |
| `async_to_sync(layer.group_send)(...)` | 4 support | Covered: receiver and type resolve through the wrapper call | `support/python/django/channels/`, `src/languages/python/channels.blood` |
| Message type from same-module constant (`EVENT = "note_added"`) | 1 support | Covered | `support/python/django/channels/example/notes/push.py`, `src/languages/python/channels.blood` |
| Message type from imported constant (`from .events import EVENT`) | 0 in fixtures; 1 local probe | Covered: probe gives `push_imported -MAY_CALL-> NoteConsumer.note_added` and `RoomConsumer.note_added` | `support/python/django/channels/example/notes/push.py`, `src/languages/python/channels.blood` |
| Unknown message type variable / type with no matching handler | 2 support (`push_unknown`, `push_none`) | Covered: no link, no guess | `support/python/django/channels/example/notes/push.py`, `src/languages/python/channels.blood` |
| Direct `ChannelLayer.send(channel, {"type": ...})` | 0 in fixtures; 1 local probe | Missing: library lists `send`, rule matches only `group_send`; probe gives no `MAY_CALL` | `support/python/django/channels/rules.yaml`, `library.yaml` |
| `channel_layer.group_add` / `group_discard` | 0 in fixtures | Library lists both methods, but no rule turns membership into a graph relation; calls remain external `CALLS` only | `support/python/django/channels/library.yaml` |

## Ranked gaps

Ranking is by evidence in the shipped fixtures and library plus link blast radius, not by
real-project frequency (not known). Each candidate is a 10-20 minute task with one support
example change and the listed edge cases.

1. **Dispatch `ChannelLayer.send` like `group_send`.**
   - Missing form: `get_channel_layer().send(channel, {"type": "note_added"})`.
   - Frequency/evidence: 0 shipped fixture; `library.yaml` already declares `send` on
     `channels.layers.ChannelLayer`, but `channels-group-send` matches only `group_send`;
     local probe produced no `MAY_CALL`.
   - Current support folder: `support/python/django/channels/` (`rules.yaml`,
     `library.yaml`).
   - First bounded task candidate: let the `channels-group-send` rule match both
     `group_send` and `send` on a `ChannelLayer` receiver, with the existing type-to-method
     mapping.
   - Proof sketch: add `push_direct` in the support example calling `layer.send("user_1",
     {"type": "note.added"})`; expected graph gains `push_direct -MAY_CALL->` both
     `note_added` methods while `push`/`push2` links stay identical.
   - Edge cases: `self.send(text_data=...)` on a consumer is not a `ChannelLayer` receiver
     and must not create `MAY_CALL`; unknown type or no matching handler gives no link;
     keyword `message={"type": ...}` works; `group_send` and wrapper forms unchanged.

2. **Cover custom consumer base `channels.consumer.AsyncConsumer`.**
   - Missing form: `class CustomConsumer(AsyncConsumer)` with event handler methods.
   - Frequency/evidence: 0 shipped fixture; `channels-consumer` implements only
     `AsyncWebsocketConsumer`, `WebsocketConsumer`, `AsyncJsonWebsocketConsumer`,
     `JsonWebsocketConsumer`; `AsyncConsumer` has no library entry.
   - Current support folder: `support/python/django/channels/` (`rules.yaml`,
     `library.yaml`).
   - First bounded task candidate: add `channels.consumer.AsyncConsumer` to the library
     and consumer base list, with one non-websocket consumer in the support example.
   - Proof sketch: add a custom consumer with `note_added`; a `group_send` with type
     `note_added` gains `MAY_CALL` to that consumer method, alongside the websocket
     consumers.
   - Edge cases: a plain class not extending `AsyncConsumer` is not collected; subclass of
     the custom consumer inherits the handler (same chain behavior as tested websocket
     subclass); unknown base gives no consumer; no change to websocket-only repositories.

3. **Decide route reachability for custom consumer handlers.**
   - Missing form: route `http:WS:/ws/notes` reaches `NoteConsumer` but its custom handler
     `note_added` has no route `IMPLEMENTS`; it is reachable only when a known sender
     supplies `MAY_CALL`.
   - Frequency/evidence: 2 custom handlers in the support example (`NoteConsumer.note_added`,
     `RoomConsumer.note_added`) with no route `IMPLEMENTS` in
     `support/python/django/channels/example/expected/graph.txt`; lifecycle methods have
     route links.
   - Current support folder: `support/python/django/channels/`; engine
     `src/languages/python/channels.blood`.
   - First bounded task candidate: define the consumer handler rule (for example methods
     named by known event types or non-lifecycle methods of a consumer) and link those
     handlers to the same routes as the consumer's lifecycle methods, or explicitly record
     why only lifecycle methods implement routes. This is a small design decision plus
     one rule/example change.
   - Proof sketch: if adopted, `NoteConsumer.note_added -IMPLEMENTS-> http:WS:/ws/notes`
     (and the other routes for that consumer) appears, while a helper method on the class
     with no event target does not; `PlainConsumer` has no handler link.
   - Edge cases: inherited handler method links through the subclass route once; methods
     named `connect`/`receive`/`receive_json`/`disconnect` are not duplicated as custom
     handlers; module-level functions such as `save_note` stay unlinked; consumer with no
     handler routes unchanged.

## Not ranked / deferred

- `ChannelLayer.group_add` and `group_discard`: the library names these methods, but the
  graph has no group-membership node or link kind today, so their calls stay ordinary
  external `CALLS`. Defer until a question needs membership; do not turn them into
  `MAY_CALL` (membership is not message dispatch).
- `ProtocolTypeRouter` and middleware wrappers (`AuthMiddlewareStack`): the local probe
  found routes through the nested dict and wrapper call, but the shipped example does not
  exercise them. Add an example line only when the real-project check shows a failure, or
  when the routing task needs an edge case.
- No real Django Channels repository was available locally; the counts are fixture
  frequencies, not a real-repository target. A real-project check is still needed before
  closing the Python/Channels wave.
