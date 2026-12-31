# Check on depth: Celery tasks and Channels consumers

Checked 2026-12-31. Scope: Celery task definitions, task calls and beat
schedules; Django Channels websocket consumers, routes and channel-layer
group messages.

No public Django/Celery/Channels checkout was available offline, so
real-repository frequencies are **not known** and are not guessed. The counts
below are measured from the two in-repo support examples (the counted
fixture), which mirror the rules and are not a real repository; whether a
local corpus has a Celery/Channels project was not tried. The two general
examples are used as regression evidence:
`support/python/messaging/celery/example/src` (Celery),
`support/python/django/channels/example/notes` (Channels),
`examples/python/celery-delay-calls`, and `examples/websocket`.

## Counts

### Celery tasks

Support folder: `support/python/messaging/celery/` (rules `celery-task`,
`celery-task-call`, `celery-send-task`, `celery-beat`).

| Form | Fixture count | Found | Support folder coverage |
|---|---:|---:|---|
| Task decorators `@shared_task` / `@app.task` | 6 (1 / 5) | 4 task topics, 2 unresolved names | covered |
| Task name from decorator path (no `name` argument) | 3 | 3 topics | covered |
| Task name from literal `name=` argument | 1 | 1 topic | covered |
| Task name from project constant `name=TASK_NAME` | 1 | 0 (module absent in fixture); probe with module present: 1/1 | covered when constant resolves |
| Task name from undefined `name=NOPE` (must not guess) | 1 | 0 | covered (stays unresolved) |
| Calls `.delay` / `.apply_async` / `.s` / `.si` | 4 (1 each) | 4 call sites link to task topics | covered |
| `app.send_task` positional literal / `name=` literal | 4 (2 / 2) | 4 call sites link to task topics | covered |
| Direct call `send_mail(order_id)` (must not publish) | 1 | 0 | covered (left out) |
| Beat schedule entries in `CELERY_BEAT_SCHEDULE` and `beat_schedule` | 5 across 2 config fields | 5 schedules, 5 `TRIGGERS` | covered |
| Schedule value forms: number / `crontab(...)` / arithmetic expression | 3 / 1 / 1 | 5 / 5 / 5 | covered (kept as written text) |

Eight task call expressions produce 4 distinct function-to-topic
`PUBLISHES_TO` links because repeated calls in one function collapse to one
link per topic. `examples/python/celery-delay-calls` confirms `.delay` and
`.apply_async` from class methods, with one direct call left out.

### Channels consumers

Support folder: `support/python/django/channels/` (rules `channels-consumer`,
`channels-lifecycle`, `channels-asgi`, `channels-group-send`, plus
`library.yaml`).

| Form | Fixture count | Found | Support folder coverage |
|---|---:|---:|---|
| WebSocket consumer classes extending a library base | 3 (`AsyncWebsocketConsumer` 3; the other 3 library bases 0) | 3 consumer types, 3 `EXTENDS` | covered |
| Project subclass of a consumer and sync `WebsocketConsumer` | 0 in fixture; probe 2/2 | endpoints and consumer typing found | covered by chain |
| Lifecycle methods `connect` / `receive` / `receive_json` / `disconnect` | 6 (3 / 1 / 1 / 1) | 15 `IMPLEMENTS` links to endpoints | covered |
| Event handler methods used by `group_send` (`note_added`) | 2 consumers | both receive `MAY_CALL` | covered |
| Route `path` literal / `path` converter / `re_path` regex | 3 / 1 / 1 | 5 endpoints | covered |
| `include(...)` with prefix | 1 | 1 endpoint `/ws/extra/pulse` | covered |
| `URLRouter` list and list concatenation (`+`) aliases | 1 router, 2 alias patterns | 2 endpoints | covered |
| Endpoint nodes and route links | 6 endpoints | 6 `ROUTES_TO`, 15 `IMPLEMENTS` | covered |
| `ProtocolTypeRouter` / `AuthMiddlewareStack` wrapping `URLRouter` | 0 in fixture; probe 1/1 | routes found | covered |
| `group_send` via `self.channel_layer`, `get_channel_layer()`, `async_to_sync` | 4 linked callers of 6 call sites | 8 `MAY_CALL` (2 consumers) | covered |
| Message `type` from literal / constant / local variable | 2 in fixture (literal 3, constant 1); local-variable probe 1/1 | 4 call sites, 8 `MAY_CALL` | covered |
| Message `type` from unknown parameter / unknown handler literal | 2 | 0 | covered (no guess) |

The fixture has three consumers, 6 endpoints, 6 `ROUTES_TO`, 15
`IMPLEMENTS`, and 8 `MAY_CALL` links. `examples/websocket` confirms Channels
routes alongside browser WebSocket requests.

### Commands used

```sh
. tools/env.sh
T=$(mktemp -d)
./grafel index support/python/messaging/celery/example/src "$T/celery"
./grafel index support/python/django/channels/example "$T/channels"
sqlite3 "$T/celery/graph.db" "select kind,count(*) from node group by kind;"
sqlite3 "$T/celery/graph.db" "select kind,count(*) from link group by kind order by kind;"
sqlite3 "$T/channels/graph.db" "select kind,count(*) from node group by kind;"
sqlite3 "$T/channels/graph.db" "select kind,count(*) from link group by kind order by kind;"
# Source form counts:
grep -rn '@shared_task' support/python/messaging/celery/example/src | wc -l             # 1
grep -rn '@app.task' support/python/messaging/celery/example/src | wc -l               # 5
grep -rnE '\.(delay|apply_async|s|si)\(' support/python/messaging/celery/example/src | wc -l  # 4
grep -rn 'send_task(' support/python/messaging/celery/example/src | wc -l              # 4
grep -rn 'class .*Consumer' support/python/django/channels/example/notes | wc -l       # 3
grep -rnE '\b(path|re_path)\(' support/python/django/channels/example/notes | wc -l    # 7 (6 routes + 1 include)
grep -rn 'group_send' support/python/django/channels/example/notes | wc -l             # 6
```

Celery node/link kinds: 7 topics, 5 schedules; 7 `SUBSCRIBES_TO`,
5 `PUBLISHES_TO`, 5 `TRIGGERS`. Channels node/link kinds: 6 endpoints;
6 `ROUTES_TO`, 15 `IMPLEMENTS`, 8 `MAY_CALL`, 32 `CALLS`.

## Ranked gaps

No form present in the counted fixtures is missed. The gaps below are forms
that the current table/engine does **not** cover, found by checking the rule
surface and small probes. Their real-repository frequency is not known;
fixture frequency is 0 unless stated.

1. **Channels channel-layer direct `send` (bounded, 15 min).**
   Current state: `library.yaml` has `ChannelLayer.send`, but
   `rules.yaml` only emits for `group_send` and `src/languages/python/channels.blood`
   only collects `channel-send` calls for `group_send`. Probe:
   `async_to_sync(layer.send)(channel, {"type": "note_added"})` produces no
   `MAY_CALL`.
   Candidate task: treat `ChannelLayer.send` with the same message-type
   dispatch as `group_send`, linking the caller to every consumer method named
   by the message `type`.
   Folders: `support/python/django/channels/rules.yaml` (add `send` to the
   call methods; no code change if the existing rule shape carries it), plus
   `support/python/django/channels/example/notes/push.py`.
   Proof sketch: add a `layer.send("chan", {"type": "note_added"})` caller ->
   gets `MAY_CALL` to both consumers' `note_added`; unknown type parameter and
   unknown handler literal stay without links; existing 6 `group_send` counts
   unchanged.

2. **Channels generic consumers `AsyncConsumer` / `SyncConsumer` (bounded, 15 min).**
   Current state: `library.yaml` lists only the four WebSocket consumer bases,
   and `rules.yaml` `channels-consumer` only matches those names. A class
   extending `channels.consumer.AsyncConsumer` gets no consumer type, so a
   `group_send` message type cannot reach its handler methods.
   Candidate task: add `channels.consumer` library types and include
   `AsyncConsumer`/`SyncConsumer` in the `channels-consumer` implements list.
   Folders: `support/python/django/channels/library.yaml`,
   `support/python/django/channels/rules.yaml`, and the support example.
   Proof sketch: a `class Raw(AsyncConsumer)` with `note_added` gets
   `MAY_CALL` from an existing `group_send`; a plain class with the same method
   gets none; WebSocket consumer counts stay unchanged.

3. **Celery legacy `@periodic_task` decorator (bounded, 10 min).**
   Current state: `celery-task` matches annotations `shared_task` and `task`
   only; `celery.decorators.periodic_task` is not recognized.
   Candidate task: match `periodic_task` as a task annotation, using the same
   task-name resolution and `SUBSCRIBES_TO` emission.
   Folders: `support/python/messaging/celery/rules.yaml` and its example.
   Proof sketch: `@periodic_task` on a function creates the same shared task
   topic and subscription as `@shared_task`; a plain function or unresolved
   name stays without a topic.

4. **Channels group membership `group_add` / `group_discard` (deferred).**
   Current state: both methods exist in `library.yaml` but no rule emits a
   link, and no existing graph normal form represents channel-group
   membership. Fixture count 0; do not invent a node/link kind without a real
   repository showing the need. A bounded follow-up only becomes an
   implementation candidate after a real-use count names the answer it should
   give.
