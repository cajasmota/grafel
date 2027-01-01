# Depth check: C# messaging (Wolverine, MediatR, MassTransit)

Checked 2026-12-31 on one public repository, `dotnet/eShop` at `f75cb1d`
(547 tracked `.cs` files; 557 indexed files). This is a bounded sample, not a
second-project comparison. MediatR is present in eShop. Wolverine and
MassTransit are not referenced anywhere in eShop, so their real-use frequency
here is zero; the Wolverine forms below come from its support example and are
marked example-only.

Counting rules:
- **Production** is tracked `src/**/*.cs`; **tests** is tracked `tests/**/*.cs`.
  Each declaration or call site is counted once, not each runtime execution.
- **Handlers** count concrete handler classes. An abstract open-generic base is
  listed separately; a concrete subclass of it is counted once.
- **Messages** count source type declarations of the framework's message
  contract (`IRequest<T>`, `INotification`, and MassTransit contracts when a
  real corpus exists). Generic wrappers are listed separately.
- **Publishers** count call sites on the framework bus/mediator, not distinct
  messages. Overloads, named arguments and cancellation tokens are noted where
  they are observed. Test mocks and assertions are reported apart from
  production calls.
- The custom `IntegrationEvent` base type in eShop is not Wolverine, MediatR or
  MassTransit; it is counted as related integration-events coverage only.

## Commands (every number)

```sh
. tools/env.sh
E=<checkout of public dotnet/eShop at f75cb1d>
OUT=<temporary index folder>
GRAFEL_METRICS=0 ./grafel index "$E" "$OUT/eshop"
# eShop: 557 files, 2074 functions, 2417 calls; csharp, docs, typescript; 0.7 s

git -C "$E" rev-parse --short HEAD                                      # f75cb1d
git -C "$E" ls-files '*.cs' | wc -l                                    # 547
git -C "$E" grep -l 'MediatR' -- '*.cs' '*.csproj' | wc -l             # 6
git -C "$E" grep -E 'IRequestHandler<' -- 'src/**/*.cs' | wc -l        # 9 declarations
git -C "$E" grep -E 'IRequestHandler<' -- 'src/**/*.cs' | grep -v 'abstract class' | wc -l  # 8 direct concrete
git -C "$E" grep -E 'class [A-Za-z0-9_]+ *: *IdentifiedCommandHandler<' -- 'src/**/*.cs' | wc -l  # 7 derived concrete
git -C "$E" grep -E 'INotificationHandler<' -- 'src/**/*.cs' | wc -l   # 7
git -C "$E" grep -E 'IPipelineBehavior<' -- 'src/**/*.cs' | wc -l      # 3
git -C "$E" grep -E ': *IRequest<' -- 'src/**/*.cs' | grep -v 'where ' | grep -v 'IPipelineBehavior' | wc -l  # 9 message declarations
git -C "$E" grep -E ': *IRequest<' -- 'src/**/*.cs' | grep -v 'where ' | grep -v 'IPipelineBehavior' | grep -v '<T' | wc -l  # 8 concrete IRequest
git -C "$E" grep -E 'class IdentifiedCommand<T, R> *: *IRequest<R>' -- 'src/**/*.cs' | wc -l  # 1 open-generic wrapper
git -C "$E" grep -E ': *INotification([^A-Za-z]|$)' -- 'src/**/*.cs' | wc -l  # 7
git -C "$E" grep -E '\.Send\(' -- 'src/**/*.cs' | grep -vE 'ClientApp/ViewModels' | wc -l  # 10 MediatR production calls
git -C "$E" grep -E '\.Publish\(' -- 'src/**/*.cs' | wc -l            # 1 MediatR production call
git -C "$E" grep -E '\.Send\(' -- 'tests/**/*.cs' | wc -l             # 10 test mock/assertion calls
git -C "$E" grep -lE 'Wolverine' -- '*.cs' '*.csproj' | wc -l          # 0
git -C "$E" grep -lE 'MassTransit' -- '*.cs' '*.csproj' | wc -l        # 0

grep -c 'SUBSCRIBES_TO' support/csharp/web/wolverine/example/expected/graph.txt  # 7
grep -c 'PUBLISHES_TO' support/csharp/web/wolverine/example/expected/graph.txt   # 5
grep -c '^topic ' support/csharp/web/wolverine/example/expected/graph.txt        # 8

sqlite3 "$OUT/eshop/graph.db" "select 'topic_nodes',extra,count(*) from node where kind=8 group by extra;"
sqlite3 "$OUT/eshop/graph.db" "select 'subscribes_to',d.extra,count(*) from link l join node d on d.id=l.dst where l.kind=7 and d.kind=8 group by d.extra;"
sqlite3 "$OUT/eshop/graph.db" "select 'publishes_to',d.extra,count(*) from link l join node d on d.id=l.dst where l.kind=8 and d.kind=8 group by d.extra;"
sqlite3 "$OUT/eshop/graph.db" "select 'other_topic_nodes',count(*) from node where kind=8 and extra not in ('integration-event-publish','wolverine-integration-handler');"
sqlite3 "$OUT/eshop/graph.db" "select 'other_topic_links',count(*) from link l join node d on d.id=l.dst where l.kind in (7,8) and d.kind=8 and d.extra not in ('integration-event-publish','wolverine-integration-handler');"
# topic nodes: 13 (12 integration-event-publish, 1 wolverine-integration-handler)
# SUBSCRIBES_TO links to topics: 10 (9 integration-event-publish, 1 wolverine-integration-handler)
# PUBLISHES_TO links to topics: 13 (all integration-event-publish)
# MediatR-specific topic nodes and links: 0
```

The 10 `SUBSCRIBES_TO` rows are links to topic nodes, not receiver
declarations; `docs/plan/checks/csharp/csharp.md` lists 18 true receivers and 18
`AddSubscription` calls, so this counts either distinct topics or 8 missing
links. Recount with these SELECTs before trusting it.

The nine `IRequestHandler` declarations are eight direct concrete handlers plus
the abstract open-generic `IdentifiedCommandHandler<T, R>`. Seven concrete
classes derive from that base (`CancelOrder`, `CreateOrder`, `SetAwaiting`,
`SetPaid`, `SetStockConfirmed`, `SetStockRejected`, `Ship`), so there are 15
concrete request-handler classes in total. The nine `IRequest` message
declarations are eight concrete commands plus the open-generic
`IdentifiedCommand<T, R>`. All MediatR handlers are scanned by the single
`AddMediatR(... RegisterServicesFromAssemblyContaining(typeof(Program)))`
registration in `Ordering.API`.

## Counts

### MediatR (observed in eShop)

| Area | Real form observed | Production | Tests | Current coverage | Current support folder |
|---|---|---:|---:|---|---|
| Handlers | Direct concrete `IRequestHandler<TRequest, TResponse>` classes with `Handle(TRequest, CancellationToken)` | 8 classes | 0 | No MediatR rules; C# records the `MediatR` import and ordinary type/call facts, but no request topic and no handler-to-request link | none |
| Handlers | Concrete classes deriving from abstract open-generic `IdentifiedCommandHandler<T, R>` | 7 classes | 0 | Not represented; inherited generic `Handle` is not tied to each subclass's request type | none |
| Handlers | Abstract open-generic `IRequestHandler<IdentifiedCommand<T, R>, R>` base | 1 class | 0 | Not represented; must stay without a guessed topic | none |
| Handlers | Concrete `INotificationHandler<TNotification>` classes with `Handle(TNotification, CancellationToken)` | 7 classes | 0 | No MediatR rules; no notification topic or subscription link | none |
| Messages | Concrete `IRequest<TResponse>` command declarations (`record` 7, `class` 1) | 8 types | 0 | Generic C# type facts only; no message/topic node | none |
| Messages | Open-generic `IRequest<R>` wrapper `IdentifiedCommand<T, R>` | 1 type | 0 | Generic C# type only; no topic | none |
| Messages | `INotification` domain-event declarations | 7 types | 0 | Generic C# type facts only; no message/topic node | none |
| Publishers | `IMediator.Send(...)` production calls (4 in API endpoints, 1 in generic identified handler, 5 in integration-event handlers) | 10 calls | 10 mock/assertion calls | No MediatR publisher rule; no `PUBLISHES_TO` link | none |
| Publishers | `IMediator.Publish(domainEvent)` loop in `MediatorExtension` | 1 call | 0 | No MediatR publisher rule; no `PUBLISHES_TO` link | none |
| Pipeline | Open-generic `IPipelineBehavior<TRequest, TResponse>` classes and `AddOpenBehavior(typeof(...))` registrations | 3 classes, 3 registrations | 0 | Not represented | none |
| Registration | `AddMediatR`, `RegisterServicesFromAssemblyContaining<Program>` | 1 registration | 0 | Not represented | none |
| Related | Custom `IntegrationEvent` publishers through an injected `IEventBus` wrapper and custom `IIntegrationEventHandler<T>` | 12 topics, 13 publishes, 9 subscribes | 0 | Partly covered by the C# integration-event rule and the Wolverine integration-handler rule; this is not MediatR | `support/csharp/messaging/integration-events/`, `support/csharp/web/wolverine/` |

MediatR summary: 15 concrete request handlers (8 direct + 7 derived), 1
abstract generic request-handler base, 7 notification handlers, 9 request
message declarations (8 concrete + 1 generic wrapper), 7 notification messages,
10 production `Send` calls, 1 production `Publish` call, 3 pipeline behaviors.
No MediatR handler, message or publisher link is produced today.

### Wolverine (0 observed in eShop; support example only)

eShop has zero Wolverine package or source references. The support folder
covers these forms in `support/csharp/web/wolverine/example/`, so the counts
are example-only and cannot rank real use.

| Area | Form covered or absent | Frequency in eShop | Example count | Current coverage | Current support folder |
|---|---|---:|---:|---|---|
| Handlers | `IIntegrationEventHandler<T>` with `Handle`/`HandleAsync`: first method parameter type becomes shared topic and `SUBSCRIBES_TO` | 0 | 3 handler links (`XHandler`, base, override) | Covered | `support/csharp/web/wolverine/` (`wolverine-integration-handler`) |
| Handlers | Convention class ending `Handler`/`Handlers`/`Consumer`/`Consumers` in a project importing Wolverine, method `Handle`/`HandleAsync`/`Consume`/`ConsumeAsync` | 0 | 3 handler links (`OrderHandler`, `OrderConsumer`, `RefundHandlers`) | Covered, gated by Wolverine namespace import | `support/csharp/web/wolverine/` (`wolverine-handler`) |
| Handlers | `AddSubscription<Event, Handler>()` call links the named handler method | 0 | 1 handler link (`SubscribedReceiver.Handle`) | Covered | `support/csharp/web/wolverine/` (`wolverine-add-subscription`) |
| Messages | Shared topic nodes created from handler parameter, subscription generic event, and publish argument types | 0 | 8 topic nodes | Covered for the example forms | `support/csharp/web/wolverine/` |
| Publishers | `IMessageBus.PublishAsync` / `SendAsync` / `InvokeAsync` taking the message as first argument | 0 | 5 publish links, 4 topics | Covered when receiver type is `Wolverine.IMessageBus` and message is argument 0 | `support/csharp/web/wolverine/` (`wolverine-publish`) |
| Publishers | Endpoint-addressed `IMessageBus.SendAsync(Uri, object)` / `InvokeAsync<T>(Uri, object)` where the message is argument 1 | 0 | 0 | Missing; argument 0 is read as the message type | `support/csharp/web/wolverine/` (gap) |
| Endpoints | `[WolverineGet/Post/Put/Delete/Patch]` HTTP attributes | 0 | 5 endpoints | Covered, outside messaging scope | `support/csharp/web/wolverine/` |

### MassTransit (0 observed in eShop)

eShop has zero MassTransit package or source references, and the repository has
no MassTransit support folder or example.

| Area | Form | Frequency in eShop | Current coverage | Current support folder |
|---|---|---:|---|---|
| Handlers | `IConsumer<TMessage>` with `Consume(ConsumeContext<TMessage> context)` and `IConsumer` base patterns | 0 | Not represented | none |
| Messages | Message contract types used as `IConsumer<T>`, `IRequestClient<T>`, publish/send generic arguments | 0 | Not represented | none |
| Publishers | `IPublishEndpoint.Publish<T>` / `IBus.Publish`, `ISendEndpointProvider.Send`, `ConsumeContext.Publish/Send`, `IRequestClient<T>.Create` | 0 | Not represented | none |
| Handlers/messages/publishers | State-machine saga (`MassTransitStateMachine<TSaga>`) and `Initially`/`During`/`When` | 0 | Not represented; not observed in this corpus | none |

## Ranked gaps

Ranked by observed production handler, message and publisher frequency in
eShop first. Wolverine and MassTransit gaps are explicitly gated on real use
because their eShop count is zero; the lower MediatR pipeline registration gap
does not create publisher or subscriber links.

### 1. MediatR direct request handlers — 8 concrete classes, 8 request messages

- **Frequency:** 8 direct concrete `IRequestHandler<TRequest, TResponse>`
  classes in `Ordering.API` (out of 15 concrete request handlers); all eight
  concrete `IRequest<TResponse>` command types are handled this way.
  `AddMediatR` discovers them by assembly scan. No test handlers.
- **Current behavior:** no MediatR rule table exists. The generic C# linker
  records `MediatR` imports and ordinary type/call/extends facts, but the
  interface implementation stays unresolved outside the project and produces
  no topic, no `SUBSCRIBES_TO` link and no handler-to-message link.
- **Bounded task candidate:** add a new `support/csharp/messaging/mediatr/`
  folder with a method rule for concrete `IRequestHandler<TRequest, TResponse>`
  classes whose `Handle`/`HandleAsync` method takes the request as parameter 0,
  emitting a shared topic named by that parameter type and `SUBSCRIBES_TO`
  from the handler method. Start with only direct handlers; leave the
  open-generic base to gap 3.
  Files: new `support/csharp/messaging/mediatr/{about.yaml,rules.yaml,example/}`,
  `src/languages/csharp/link_nodes.blood` (gate `implements` rules by imports).
  Input:
  `class CancelOrderCommandHandler : IRequestHandler<CancelOrderCommand, bool> { public Task<bool> Handle(CancelOrderCommand command, CancellationToken ct) => ...; }`.
  Output: `topic CancelOrderCommand` and
  `CancelOrderCommandHandler.Handle -SUBSCRIBES_TO-> CancelOrderCommand`.
- **Edge cases to keep in the example:** an interface declaration
  `Handle(T request)` gives nothing; a project interface named
  `IRequestHandler` that is not from MediatR gives nothing; a method whose
  first parameter is a generic type parameter (`Handle(T request)`) gives no
  guessed topic; an ordinary `*Handler.Handle(XMessage)` in a project with
  MediatR imports but no `IRequestHandler` contract stays untouched; the same
  request name in two services is one shared topic node.
- **Proof sketch:** add the direct handler plus lookalikes to the new support
  example, rebuild and run `python3 tools/examples.py messaging/mediatr`;
  index eShop and assert the eight direct handler methods have
  `SUBSCRIBES_TO` links to their request topics, while the abstract
  `IdentifiedCommandHandler` base and the seven derived handlers produce no
  guessed MediatR link yet.

### 2. MediatR notification handlers and `Publish` — 7 handlers, 7 notifications, 1 call

- **Frequency:** 7 concrete `INotificationHandler<TNotification>` classes and
  7 `INotification` declarations, all in `Ordering.API`/`Ordering.Domain`. One
  production `IMediator.Publish(domainEvent)` call site in the
  `MediatorExtension` loop dispatches the stored domain-event list; 0 test
  calls.
- **Current behavior:** no notification rule, no notification topic node and
  no `PUBLISHES_TO`/`SUBSCRIBES_TO` link. The current integration-event rule
  is keyed to `IntegrationEvent` and does not match MediatR notifications.
- **Bounded task candidate:** extend the new MediatR folder with a method rule
  for `INotificationHandler<TNotification>.Handle` (topic from parameter 0 or
  the implemented interface type argument) and a library/call rule for
  `IMediator.Publish` with a locally known notification type. Keep the
  `Publish(domainEvent)` loop case out of the first task until the value
  follower can name the element type; the handler and message side is the
  bounded part.
  Files: `support/csharp/messaging/mediatr/rules.yaml`,
  `support/csharp/messaging/mediatr/library.yaml` (if `MediatR.IMediator` is
  needed), `support/csharp/messaging/mediatr/example/`.
  Input:
  `class OrderCancelledDomainEventHandler : INotificationHandler<OrderCancelledDomainEvent> { public Task Handle(OrderCancelledDomainEvent e, CancellationToken ct) => ...; }`.
  Output: `topic OrderCancelledDomainEvent` and
  `OrderCancelledDomainEventHandler.Handle -SUBSCRIBES_TO-> OrderCancelledDomainEvent`.
- **Edge cases to keep in the example:** a plain class with `Handle` and no
  MediatR notification contract gives nothing; an `IRequestHandler<T, R>` class
  must not become a notification handler; an unknown/interface-only
  `INotificationHandler<T>` declaration gives nothing; multiple notification
  handlers for one notification share one topic and each has its own
  `SUBSCRIBES_TO` link.
- **Proof sketch:** add one notification handler, one duplicate-topic handler
  and a non-MediatR lookalike to the MediatR example; rebuild and run
  `python3 tools/examples.py messaging/mediatr`; index eShop and assert seven
  notification handler link targets and one shared topic per notification
  type, with no extra links from command handlers.

### 3. MediatR open-generic identified-command handlers — 7 derived classes

- **Frequency:** 7 concrete subclasses of the abstract open-generic
  `IdentifiedCommandHandler<T, R>` (`Cancel`, `CreateOrder`, `SetAwaiting`,
  `SetPaid`, `SetStockConfirmed`, `SetStockRejected`, `Ship`). They all inherit
  the base `Handle(IdentifiedCommand<T, R>, CancellationToken)` and are
  discovered by the same assembly scan; together with the eight direct
  handlers this completes the 15 concrete request handlers.
- **Current behavior:** the open-generic base's method parameter is `T`, not a
  concrete project type, so the rule from gap 1 must skip it. The derived
  classes have no own `Handle` method and no link to their concrete
  `IdentifiedCommand<..., bool>` topic.
- **Bounded task candidate:** follow a project base class's generic arguments
  from each derived handler to the base method parameter, so each subclass
  gets a topic for its concrete `IdentifiedCommand<T, R>` instantiation and a
  `SUBSCRIBES_TO` link from the inherited handler method; keep the abstract
  base and unresolved generic chains silent.
  Files: the C# handler rule path used by the MediatR folder, plus
  `support/csharp/messaging/mediatr/example/` and its expected graph.
  Input:
  `abstract class IdentifiedCommandHandler<T, R> : IRequestHandler<IdentifiedCommand<T, R>, R>` plus
  `class CancelOrderIdentifiedCommandHandler : IdentifiedCommandHandler<CancelOrderCommand, bool>`.
  Output: `topic IdentifiedCommand<CancelOrderCommand, bool>` (or the chosen
  canonical generic name) and a link from the inherited handler method to it.
- **Edge cases to keep in the example:** the abstract open-generic base itself
  gives no topic; a subclass of an unrelated generic base gives nothing; an
  open generic argument (`T`) without a concrete substitution gives nothing;
  the seven concrete subclasses keep distinct topics even when their wrapped
  command types differ; direct handlers from gap 1 are unchanged.
- **Proof sketch:** add the abstract base plus one concrete subclass and one
  unrelated generic base lookalike to the example; assert the subclass gets
  one topic and link and the base/lookalike get none; index eShop and assert
  all seven derived handlers now have links to their identified-command
  topics, bringing MediatR request-handler coverage from 8/15 to 15/15.

### 4. MediatR `Send` publishers — 10 production calls, 10 test mocks

- **Frequency:** 10 production `IMediator.Send(...)` calls: 4 in
  `OrdersApi` (one `IdentifiedCommand<CancelOrderCommand, bool>`, one
  `IdentifiedCommand<ShipOrderCommand, bool>`, one
  `IdentifiedCommand<CreateOrderCommand, bool>`, and one
  `CreateOrderDraftCommand`), 1 in `IdentifiedCommandHandler` sending the
  generic `command`, and 5 in integration-event handlers sending five concrete
  commands. Ten test mock/assertion calls in `Ordering.UnitTests` are not
  production publishers.
- **Current behavior:** no call rule for `MediatR.IMediator.Send` or its
  generic overload; local variables and generic wrappers are not tied to a
  message topic, so no `PUBLISHES_TO` links exist.
- **Bounded task candidate:** add a call rule/library type for
  `MediatR.IMediator.Send` (and `Send<TResponse>` when resolved) that reads
  the message argument's project type, including a local initialized with
  `new X(...)`, a concrete generic instantiation, or a typed method parameter,
  and emits `PUBLISHES_TO` the message topic; leave unknown/dynamic arguments
  unresolved.
  Files: `support/csharp/messaging/mediatr/library.yaml`,
  `support/csharp/messaging/mediatr/rules.yaml`, and the MediatR example.
  Input:
  `var command = new CancelOrderCommand(orderId); await mediator.Send(command);`.
  Output: `topic CancelOrderCommand` and
  `CancelOrder -PUBLISHES_TO-> CancelOrderCommand` (caller function name from
  source).
- **Edge cases to keep in the example:** `Send` on a non-MediatR receiver or a
  project `IMediator` interface gives nothing; a local assigned a non-request
  type gives nothing; a parameter typed `IRequest<R>` or `T` gives no guessed
  concrete message; `Send(command, cancellationToken)` keeps the same link;
  the test mock calls do not add production topics; `Publish` is not matched
  by the `Send` rule.
- **Proof sketch:** add direct-new, local-typed, named-argument and
  cancellation-token call forms plus a non-MediatR lookalike to the example;
  rebuild and run `python3 tools/examples.py messaging/mediatr`; index eShop
  and assert the 10 production Send sites resolve to their project request
  topics (the generic base call may remain unresolved and is reported, not
  counted as a wrong link), and the 10 test mock sites add nothing.

### 5. Wolverine endpoint-addressed `SendAsync`/`InvokeAsync` overloads — 0 in eShop

- **Frequency:** 0 in eShop, 0 in the current support example. Ranked below
  MediatR because there is no real-use evidence; do not implement from this
  sample alone. The existing Wolverine folder covers the first-argument message
  forms only.
- **Current behavior:** the three `wolverine-publish` call rules for
  `Wolverine.IMessageBus` always take `arg: 0` as the topic type. A
  Wolverine overload that names a destination/endpoint first and passes the
  message second reads the destination as the message and misses the real
  message topic.
- **Bounded task candidate:** teach the Wolverine publish call rules to read
  message argument 1 when argument 0 is a known destination (`Uri` or a method
  overload whose first parameter is a destination), while keeping argument 0
  for `PublishAsync`/`SendAsync(message)` and keeping unknown receivers
  silent. Add these overloads to the Wolverine example only after a real
  repository uses one.
  Files: `support/csharp/web/wolverine/rules.yaml` (and its generated table
  via the normal build), `support/csharp/web/wolverine/example/`.
  Input:
  `await bus.SendAsync(new Uri("queue://orders"), new ShipOrder(id));` and
  `await bus.InvokeAsync<Guid>(new Uri("queue://orders"), new ReceiveAdr(deadline));`.
  Output: `PUBLISHES_TO` `ShipOrder` and `ReceiveAdr` from the calling
  functions.
- **Edge cases to keep in the example:** `bus.SendAsync(new ShipOrder(id))`
  still uses argument 0; a non-`IMessageBus` receiver gives nothing; a dynamic
  destination gives no endpoint fact and no guessed topic; a destination-looking
  first argument on a different bus method does not shift the message index;
  handler and `AddSubscription` behavior is unchanged.
- **Proof sketch:** extend the Wolverine example with both endpoint-addressed
  overloads and a lookalike ordinary project method named `SendAsync`; rebuild
  and run `python3 tools/examples.py csharp/web/wolverine`; assert the new
  publish links appear and the existing 7 handler links / 5 publish links do
  not change; index eShop and assert the Wolverine topic count stays 0 because
  eShop has no Wolverine references.

### 6. MassTransit consumer handlers and messages — 0 in eShop

- **Frequency:** 0 package references and 0 source uses in eShop. No support
  example exists. This is a known framework surface, not a measured form in
  the corpus; verify against a public MassTransit repository before
  implementation.
- **Current behavior:** no MassTransit rule table, library types, example or
  topic/link handling. The C# extractor can record imports and ordinary
  types, but `IConsumer<T>`/`ConsumeContext<T>` have no support semantics.
- **Bounded task candidate:** create a minimal
  `support/csharp/messaging/masstransit/` folder for the consumer contract
  only: a class implementing `MassTransit.IConsumer<TMessage>` with a
  `Consume(ConsumeContext<TMessage> context)` method (also `ConsumeAsync`
  if found in the real sample) emits a shared topic named by `TMessage` and a
  `SUBSCRIBES_TO` link from `Consume`. Do not attempt `IPublishEndpoint`,
  request/response clients or sagas in this first task.
  Files: new
  `support/csharp/messaging/masstransit/{about.yaml,rules.yaml,example/}`,
  `src/languages/csharp/link_nodes.blood` (gate `implements` rules by imports).
  Input:
  `class OrderSubmittedConsumer : IConsumer<OrderSubmitted> { public Task Consume(ConsumeContext<OrderSubmitted> context) => ...; }`.
  Output: `topic OrderSubmitted` and
  `OrderSubmittedConsumer.Consume -SUBSCRIBES_TO-> OrderSubmitted`.
- **Edge cases to keep in the example:** an interface declaration
  `Consume(ConsumeContext<T>)` gives nothing; a project interface named
  `IConsumer` that is not MassTransit gives nothing; a `Consume` method on a
  class without the MassTransit consumer contract gives nothing; a generic
  message type parameter (`IConsumer<T>`) gives no guessed topic; two consumers
  of the same message share one topic; handler method parameter types other
  than `ConsumeContext<T>` do not invent a topic.
- **Proof sketch:** add the consumer plus project-interface and wrong-method
  lookalikes to the new MassTransit example; rebuild and run
  `python3 tools/examples.py messaging/masstransit`; assert exactly the
  consumer topic and subscription link; confirm eShop still has 0 MassTransit
  topics and links. A follow-up bounded task covers
  `IPublishEndpoint.Publish<T>` / `ISendEndpointProvider.Send` and
  `ConsumeContext.Publish` only after a real repository shows which overloads
  are used.

### 7. MediatR pipeline behaviors and registration — 3 behaviors, 1 registration

- **Frequency:** 3 open-generic `IPipelineBehavior<TRequest, TResponse>`
  classes (`LoggingBehavior`, `ValidatorBehavior`, `TransactionBehavior`), 3
  `cfg.AddOpenBehavior(typeof(...))` registrations and 1 `AddMediatR` +
  `RegisterServicesFromAssemblyContaining<Program>` call in
  `Ordering.API/Extensions/Extensions.cs`. No tests. Ranked last because it
  does not create a message publisher or subscriber link, but it is a real
  MediatR form with bounded registrations.
- **Current behavior:** the registration and pipeline behavior types are
  visible as ordinary C# types/calls/imports; no MediatR registration fact,
  pipeline node or behavior relation is emitted.
- **Bounded task candidate:** add a narrow call rule for literal
  `AddOpenBehavior(typeof(TBehavior))` on MediatR options and record the closed
  behavior type; do not try to model middleware order or per-request
  application in this first task.
  Files: `support/csharp/messaging/mediatr/rules.yaml` and its example.
  Input:
  `cfg.AddOpenBehavior(typeof(LoggingBehavior<,>));`.
  Output: one registration fact/link naming `LoggingBehavior`.
- **Edge cases to keep in the example:** a dynamic `AddOpenBehavior(typeVar)`
  gives nothing; a non-MediatR `AddOpenBehavior` method gives nothing;
  `AddMediatR` with assembly scan is recorded only as a registration fact, not
  guessed as a handler list; generic open behavior notation stays as written;
  pipeline order is not claimed.
- **Proof sketch:** add literal open-generic and dynamic/non-MediatR lookalike
  calls to the MediatR example; rebuild and run
  `python3 tools/examples.py messaging/mediatr`; index eShop and assert 3
  behavior registrations are found for the 3 declared behaviors and no order
  link is invented.

## Open

- Only one public C# project (`dotnet/eShop`, 547 `.cs` files) was available
  for this check. MediatR counts are real-use counts from that repository;
  Wolverine and MassTransit are absent, so their ranks are provisional and
  must be rechecked on a public repository that actually references them.
- eShop uses MediatR with global usings and assembly scanning; no
  `IRequestHandler`/`INotificationHandler` type-level link is present in the
  current graph, and the MediatR import is the only MediatR fact found. This
  is coverage absence, not a wrong MediatR link.
- The custom `IntegrationEvent` machinery in eShop is a separate messaging
  mechanism from Wolverine, MediatR and MassTransit. Its current
  integration-event coverage (12 topics, 13 publishes, 9 subscribes, plus one
  custom `IIntegrationEventHandler<T>` topic classified under Wolverine)
  overlaps the Wolverine folder name but is not a Wolverine package result.
- Wolverine endpoint attributes are already covered by
  `support/csharp/web/wolverine/`; they are listed for completeness and
  excluded from the ranked messaging gaps.
- MassTransit request/response, send endpoints, sagas and `ConsumeContext`
  publisher methods were not counted beyond the zero corpus references and
  are deferred to later tasks after a real sample.
