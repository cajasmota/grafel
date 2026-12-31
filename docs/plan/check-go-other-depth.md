# Check: Go messaging, AWS SDK v2, DI and testing depth

Checked 2026-12-31 against the available public Go repositories (read only):
`chi` at `7a71d40` (91 `.go` files, 36 `_test.go`), `golang-echo-realworld-example-app`
at `e578590` (24 `.go`, 3 `_test.go`), and `golang-gin-realworld-example-app` at
`de2be2a` (21 `.go`, 4 `_test.go`). These are local read-only checkouts under
`$CORPORA`; no other Go repository was available.

Counts are from those three repositories unless marked "probe" (a temporary fixture
used only to check existing behavior). Zero means the library was not imported or called
in these three repositories, not that it is absent in other Go repositories. Forms in
zero-frequency rows are public package-level candidates only; confirm them on a real
repository before opening an implementation task.

Commands used for the source counts and graph checks:
```sh
. tools/env.sh
# $CORPORA: local checkout directory; $T: temporary directory outside the repo
E=$CORPORA/golang-echo-realworld-example-app
G=$CORPORA/golang-gin-realworld-example-app
GRAFEL_METRICS=0 ./grafel index "$E" "$T/echo"
GRAFEL_METRICS=0 ./grafel index "$G" "$T/gin"
# source counts: grep -rn / grep -rhoE / python3 regex pass over *.go for imports,
# calls and struct tags; graph counts: sqlite3 on node, link, import and outside.
sqlite3 "$T/echo/graph.db" "select count(*) from link l join outside o on o.id=-l.dst where o.name like '%testify%' and l.kind=1;"  # 57
sqlite3 "$T/echo/graph.db" "select count(*) from link l join outside o on o.id=-l.dst where o.name like '%validator%' and l.kind=1;"  # 2
sqlite3 "$T/gin/graph.db"  "select count(*) from link l join outside o on o.id=-l.dst where o.name like '%testify%' and l.kind=1;"  # 84
sqlite3 "$T/gin/graph.db"  "select count(*) from link l join outside o on o.id=-l.dst where o.name like '%validator%' and l.kind=1;"  # 5
```
Graph links collapse many source calls in one function to one function/target link;
source call sites and function/target pairs are reported separately below.

## Counts

### Kafka/RabbitMQ/NATS clients

No Go file in the three repositories imports or calls a Kafka, RabbitMQ or NATS client:
`github.com/segmentio/kafka-go`, `github.com/Shopify/sarama`, `github.com/IBM/sarama`,
`github.com/rabbitmq/amqp091-go`, `github.com/streadway/amqp`,
`github.com/nats-io/nats.go` each have 0 import lines and 0 call sites.

| Library / form | Frequency in samples | Current coverage / support folder | Gap or candidate |
|---|---:|---|---|
| `github.com/segmentio/kafka-go`: `&kafka.Writer{Topic: "..."}` then `WriteMessages`; `kafka.NewWriter(kafka.WriterConfig{Topic: "..."})`; `kafka.NewReader(kafka.ReaderConfig{Topic: "..."})` then `ReadMessage`/`FetchMessage`; `kafka.Message{Topic: "..."}` | 0 imports/calls; covered forms in `queues.yaml` | Covered: `support/go/messaging/kafka-go/` (`queues.yaml` only, no `example/`) | Covered; no example or lookalikes exist |
| Sarama: `producer.SendMessage(&sarama.ProducerMessage{Topic: "..."})`; `consumer.ConsumePartition("...", ...)`; consumer-group `ConsumeClaim` | 0 imports/calls | None; no Go client folder (`support/go/messaging/sarama/` absent) | Missing form; ranked candidate 4 |
| RabbitMQ Go: `ch.PublishWithContext(ctx, exchange, routingKey, ...)` / `ch.Publish(exchange, routingKey, ...)`; `ch.Consume(queue, ...)` | 0 imports/calls | None; no `amqp091` folder | Missing form; ranked candidate 5 |
| NATS Go: `nc.Publish(subject, data)`; `nc.Subscribe(subject, cb)`; `nc.QueueSubscribe(subject, queue, cb)`; JetStream `js.Publish(subject, ...)` / `js.Subscribe(subject, ...)` | 0 imports/calls | None; no `support/go/messaging/nats/` folder | Missing form; ranked candidate 6 |

### AWS SDK v2

`github.com/aws/aws-sdk-go-v2` has 0 imports and 0 call sites in the three samples.
The shared AWS table and follower already cover Go SDK v2 forms exercised by
`examples/calls/go`: SQS `SendMessage` with `QueueUrl`, DynamoDB `PutItem`, `GetItem`
and `BatchWriteItem` with `TableName`/`RequestItems`, including `aws.String(...)`,
constant/env settings and calls through struct fields or package clients. Its expected
graph has SQS `SENDS_TO`, DynamoDB `WRITES`/`READS` and setting/open results; this is
existing example coverage, not sample frequency.

| Form | Frequency in samples | Current coverage / support folder | Gap or candidate |
|---|---:|---|---|
| `config.LoadDefaultConfig(context)` followed by `dynamodb.NewFromConfig(cfg)`, `sqs.NewFromConfig(cfg)`, `s3.NewFromConfig(cfg)`, then a service call | 0 imports/calls | Shared follower `src/systems/values/aws/aws_calls.blood` + `rules/calls/aws.json`; service metadata under `support/cloud/aws/<service>/`; no Go support folder | Not in the existing Go example; verify and extend in ranked candidate 3 |
| DynamoDB `PutItem`/`GetItem`/`BatchWriteItem`/`Query` with `&dynamodb.PutItemInput{TableName: aws.String("...")}` (and literals/constants/settings) | 0 real imports/calls; covered in `examples/calls/go` | Covered by shared `rules/calls/aws.json` and `src/systems/values/aws/`; no `support/go/cloud` folder | Covered for the example forms; no real repository count here |
| SQS `SendMessage` with `QueueUrl`; S3 `GetObject`/`PutObject` with `Bucket`; other table operations | 0 real imports/calls | Shared operation table lists SQS, SNS, DynamoDB, Kinesis, Events, S3, Step Functions, Lambda and Cognito operations; `examples/calls/go` only exercises SQS and DynamoDB | Candidate 3 checks the unexercised constructor/parameter and service forms before widening tables |

A temporary probe with 5 Go functions (DynamoDB/S3/SQS literal inputs, a typed client
parameter, a global, a struct field and a local `NewFromConfig` client) produced 0 AWS
links when indexed without a reachable handler root; it emitted only outside `CALLS`.
The existing `examples/calls/go` shows the follower is reachable when its handler call
graph is present, so this probe is not counted as sample frequency.

### Wire/FX

Neither `github.com/google/wire` nor `go.uber.org/fx` has an import or call in the three
samples (0 imports/calls). A temporary probe showed that the generic Go callback linker
already emits `MAY_CALL` links (kind 10) for literal function references passed to
`wire.NewSet`, `wire.Build`, `fx.Provide` and `fx.Invoke`: it produced 2 such links from
the file/package variable and 2 from the function containing the calls. There is no
support folder for either library.

| Form | Frequency in samples | Current coverage / support folder | Gap or candidate |
|---|---:|---|---|
| Wire `var Set = wire.NewSet(NewRepo, NewService)`, `wire.Build(NewRepo, NewService)` | 0 imports/calls; probe: literal refs get `MAY_CALL` | Generic `src/languages/go/link_callbacks.blood`; no `support/go/build/wire/` | Literal callback links exist; `wire.Bind`/named sets are not modeled; ranked candidate 7 |
| FX `fx.New(fx.Provide(NewRepo, NewService))`, `fx.Invoke(NewService)` | 0 imports/calls; probe: literal refs get `MAY_CALL` | Generic `src/languages/go/link_callbacks.blood`; no `support/go/framework/fx/` | Literal callback links exist; modules/annotations are not modeled; ranked candidate 8 |

### Validation (go-playground/validator)

Two of the three repositories use the library (2 of 2 realworld applications; `chi` has
0): Echo imports `gopkg.in/go-playground/validator.v9` in 2 files; Gin imports
`github.com/go-playground/validator/v10` in 2 files. Source has 37 struct-tag
occurrences: 10 `validate:"..."` in Echo (`handler/request.go`) and 27 `binding:"..."`
in Gin (`articles/validators.go`, `users/validators.go`, plus 7 in `common/*_test.go`).

| Form | Frequency in samples | Current coverage / support folder | Gap or candidate |
|---|---:|---|---|
| Struct tags: `validate:"required,email"` (Echo) and `binding:"required,min=4"` / custom `notnull` (Gin) | 37 tag occurrences in 5 files across 2 projects (10 validate + 27 binding) | None; no `support/go/web/validator/` folder; Go `F` rows keep the tag text, but it is not a graph fact | Missing tag facts; ranked candidate 2 |
| Echo: `validator.New()` (1), `v.validator.Struct(i)` (1), `err.(validator.ValidationErrors)` (1) | 3 validator call/assertion sites in 1 file | Shared outside `CALLS`: 2 calls + 2 import links; no validation facts | Calls covered as outside; `ValidationErrors` assertion has no graph fact; candidate 2 |
| Gin: `binding.Validator.Engine().(*validator.Validate)`, `RegisterCustomTypeFunc` (1), `RegisterValidation` (1), `validator.FieldLevel.Field` (1), `validator.FieldError.Tag/Param` (2), `validator.ValidationErrors` assertion | 7 call/assertion sites in 2 files (`common/nullable.go`, `common/utils.go`) | Shared outside `CALLS`: 5 calls + 2 import links; no validation facts | Calls covered as outside; tags and error type forms missing; candidate 2 |

Total validator graph links in the two projects: 11 (4 imports + 7 outside calls). No
validator rule, node or fact exists today.

### Testify

Both realworld applications use `github.com/stretchr/testify/assert`; `chi` has 0
imports/calls. Neither repository imports `require` (0).

| Form | Frequency in samples | Current coverage / support folder | Gap or candidate |
|---|---:|---|---|
| Direct package calls: `assert.Equal`, `assert.NoError`, `assert.Contains`, etc. | Echo: 116 call sites in 2 test files (24 test functions, 57 function/method pairs); 57 outside `CALLS` + 2 imports = 59 graph links | Covered as outside `CALLS`; no `support/go/test/testify/` folder | Covered for direct package calls |
| Receiver constructor: `assert := assert.New(t)` / `asserts := assert.New(t)` | Gin: 84 call sites in 84 test functions; 84 outside `CALLS` + 4 imports = 88 graph links | Covered only as outside call to `assert.New`; return type is not followed; no support folder | Constructor call covered; receiver type missing |
| Method-style assertions on a local from `assert.New(t)`: `asserts.Equal`, `asserts.NoError`, `asserts.Contains`, etc. (and local `assert` shadowing the package) | Gin: 365 call sites in 179 file/function/method pairs (363 on `asserts`, 2 on local `assert`) | None: 0 links; receiver stays unknown, no support folder | Missing form; ranked candidate 1 |

## Ranked gaps

Ranked by observed frequency first, then by blast radius; rows with zero observed use
are kept as bounded candidates but wait for a real repository check before opening.

1. **Go testify method-style assertions (365 call sites, 179 pairs in one project).**
   Goal: a local assigned from `assert.New(t)` has library type
   `github.com/stretchr/testify/assert.Assertions`, and calls on it link to
   `ext:github.com/stretchr/testify/assert.Assertions.<Method>` (including a local
   named `assert` that shadows the package). Folders: new
   `support/go/test/testify/` (`about.yaml`, `library.yaml`, `example/`),
   `src/languages/go/link_infer.blood` (local type from package-function return),
   `src/languages/go/link_load.blood` (library constructor return type), and
   `src/support/library.blood` if package functions need a library return entry.
   Proof sketch: add `a := assert.New(t); a.Equal(1, 1)` and a lookalike
   `f := fake.New(); f.Equal(1, 1)` to the example; before the change the expected
   `TestX -CALLS-> outside ext:github.com/stretchr/testify/assert.Assertions.Equal`
   line is missing, after `python3 tools/examples.py --write <name>` it exists while the
   fake receiver stays a project/external non-testify target. Edge cases: variable
   named `assert`; direct `assert.Equal` unchanged; unknown constructor return gives no
   testify link; `assert.New(t)` followed by an unknown method name stays outside/unknown;
   `require.New(t)` is a later extension, not part of this bounded task.

2. **Go validator struct tags and error types (37 tags, 3 type assertions in two projects).**
   Goal: existing Go `F` struct-tag text for a support-declared tag key (`validate`,
   `binding`) becomes a validation fact on its owning type, visible in `show TYPE`,
   and the tag vocabulary is kept in a support table rather than in code. Folders:
   new `support/go/web/validator/` (`about.yaml`, `rules.yaml`, `example/`),
   `src/languages/go/link_load.blood` (pass tag text through), and
   `src/languages/go/link_nodes.blood` (emit the fact on the type).
   Proof sketch: example input `type CreateUser struct { Email string \`json:"email"
   validate:"required,email"\` }` must show `validate=required,email`; a lookalike
   `json:"validate:required"`, unknown tag key, or a tag on a non-struct must produce
   nothing. Edge cases: both `validate` and `binding` keys; multiple tags on one field
   joined deterministically; tests included as in the real projects; empty tag value
   skipped; `ValidationErrors`/`errors.As` remain unresolved rather than guessed.
   Implementation starts with the support table and one Go example; no program schema
   change unless the existing fact mechanism cannot hold the tag.

3. **Go AWS SDK v2 config-constructed clients and parameter receivers (0 sampled uses).**
   Goal: verify and cover `config.LoadDefaultConfig(ctx)` + `<service>.NewFromConfig(cfg)`
   clients and typed `*<service>.Client` parameters/fields/globals with literal
   `*Input{Key: aws.String("...")}` inputs, resolving the same shared AWS
   `SENDS_TO`/`READS`/`WRITES` links as the existing `examples/calls/go` forms. Folders:
   `src/systems/values/aws/aws_calls.blood`, `rules/calls/aws.json` (only if a gate or
   operation is absent); add a Go fixture under `examples/calls/go/` or a new Go AWS
   example and update `expected/graph.txt`. Proof sketch: add the example first; if
   every literal constructor/parameter form already gives the expected AWS link, close
   this candidate as covered and change no code. Otherwise the example's
   `NewFromConfig`/typed-parameter calls have no AWS resource link before the change and
   one link per literal call after it, while the lookalike with a dynamic table/setting
   stays open or unresolved. Edge cases: parameter vs field vs global; local variable
   from `NewFromConfig`; unset env keeps `sqs:${...}` setting; unknown input gives no
   link; S3/SQS/DynamoDB service variants; do not widen a service table without a real
   repository check.

4. **Sarama Kafka producer and partition consumer queue table (0 sampled uses).**
   Goal: support `github.com/IBM/sarama` and `github.com/Shopify/sarama` with literal
   `ProducerMessage.Topic` sends and `ConsumePartition` receives. Folders: new
   `support/go/messaging/sarama/` (`about.yaml`, `queues.yaml`, `example/`); one module
   per folder in the existing `queues.yaml` schema, so two module paths need two folders
   or a schema change. Proof sketch: `p.SendMessage(&sarama.ProducerMessage{Topic: "orders"})` gives
   `SENDS_TO orders`, `c.ConsumePartition("audit", ...)` gives `RECEIVES_FROM audit`;
   a lookalike project type with `SendMessage`, a dynamic topic, and an unknown message
   field give no link. Edge cases: async producer shares the same method; consumer group
   `ConsumeClaim` is a later task; separate folders give separate kinds until the schema changes.

5. **RabbitMQ amqp091-go publish/consume queue table (0 sampled uses).**
   Goal: support `github.com/rabbitmq/amqp091-go` literal routing-key publish and queue
   consume; map the routing key/first queue argument to a shared queue node. Folders:
   new `support/go/messaging/amqp091/` (`about.yaml`, `queues.yaml`, `example/`).
   Proof sketch: `ch.PublishWithContext(ctx, "", "orders", false, false, msg)` gives
   `SENDS_TO orders`; `ch.Consume("audit", ...)` gives `RECEIVES_FROM audit`; a
   lookalike non-channel receiver, dynamic routing key, empty exchange without key, and
   `QueueDeclare` alone give no send/receive link. Edge cases: legacy `Publish` and
   `PublishWithContext`; `Consume` callback absent in Go (receive at call); exchange
   routing is not guessed when the key is unknown.

6. **NATS Go core publish/subscribe/queue-subscribe table (0 sampled uses).**
   Goal: support `github.com/nats-io/nats.go` literal subjects on `Publish`,
   `Subscribe`, and `QueueSubscribe`; JetStream is separate. Folders: new
   `support/go/messaging/nats/` (`about.yaml`, `queues.yaml`, `example/`).
   Proof sketch: `nc.Publish("orders", b)` gives `SENDS_TO orders`,
   `nc.Subscribe("audit", cb)` gives `RECEIVES_FROM audit`, and
   `nc.QueueSubscribe("work", "q", cb)` gives `RECEIVES_FROM work`; a lookalike local
   type, dynamic subject, and `nats.Connect` alone give no link. Edge cases: callback
   handler on the call; queue group does not rename the subject; JetStream
   `js.Publish`/`js.Subscribe` are a later task.

7. **Wire bind/provider set forms (0 sampled uses; literal refs already get `MAY_CALL`).**
   Goal: make `wire.Bind(new(Interface), new(Impl))` record the interface/implementation
   relationship while retaining the literal provider references already emitted by the
   generic callback linker. Folders: new `support/go/build/wire/`
   (`about.yaml`, `rules.yaml`, `example/`), `src/languages/go/link_callbacks.blood`
   only if a named-set variable needs its own source node. Proof sketch: add
   `wire.Bind(new(Store), new(*SQLStore))` to the example and expect one
   `IMPLEMENTS`/binding result for `SQLStore` to `Store`; a lookalike
   `wire.Bind(new(Store), impl)` (not a type expression) and an unrelated constructor
   must give nothing; `wire.NewSet(NewRepo)` keeps its existing `MAY_CALL` link.
   Edge cases: pointer `new(*Impl)` normalization; missing interface/impl type gives
   nothing; no Wire import means no rule; no cycle resolution in this task.

8. **FX module and annotation forms (0 sampled uses; literal refs already get `MAY_CALL`).**
   Goal: cover `fx.Module("name", fx.Provide(NewRepo), fx.Invoke(NewService))` and
   `fx.Annotate(...)` literal provider references without changing the existing
   `fx.New`/`fx.Provide` callback links. Folders: new `support/go/framework/fx/`
   (`about.yaml`, `rules.yaml`, `example/`), `src/languages/go/link_callbacks.blood`
   for literal module/annotation arguments. Proof sketch: module example gives the same
   `MAY_CALL` links from its enclosing function/file to `NewRepo`/`NewService`; a
   lookalike `fx.Provide(dynamicProvider)` and a non-FX function with the same name
   give no FX link. Edge cases: nested modules; `fx.Invoke` with literal vs variable;
   no runtime graph/DI resolution claimed beyond literal provider references.

## Coverage summary

- Covered today: Kafka (`segmentio/kafka-go`) via `support/go/messaging/kafka-go/`;
  AWS SDK v2 literal SQS/DynamoDB forms via shared `rules/calls/aws.json` and
  `src/systems/values/aws/` (checked in `examples/calls/go`); direct testify package
  calls as outside `CALLS`; validator call expressions as outside `CALLS`; Wire/FX
  literal provider references as generic `MAY_CALL`.
- Missing today: testify `assert.New(t)` receiver typing (365 calls), validator tags
  and error type facts (37 tags, 3 assertions), Sarama/RabbitMQ/NATS client tables
  (0 sampled), Wire/FX dedicated support (only literal generic callbacks), and
  AWS SDK v2 config/parameter forms outside the current example.
