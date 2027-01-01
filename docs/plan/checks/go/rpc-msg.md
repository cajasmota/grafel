# Check on real projects: Go gRPC/protobuf and messaging clients

Checked 2026-12-31. Scope: gRPC/protobuf services and Kafka, RabbitMQ and NATS
clients written in Go.

**Evidence limit.** No public Go project with gRPC or a messaging client is
present in the available corpora. Only two public Go projects are available:
`golang-gin-realworld-example-app` at `de2be2a` and
`golang-echo-realworld-example-app` at `e578590`. Neither has a `.go` import of
gRPC, Kafka, RabbitMQ or NATS; the gin project has only an indirect
`google.golang.org/protobuf` module entry in `go.mod`, and neither has a
`.proto` file. Network access was not used. Therefore real-project frequency in
gRPC or messaging applications is **not known**. Counts below report:

1. occurrences in the two available public Go repositories (first number);
2. positive sites in the existing real-form fixture `examples/go/small/d`
   (second number), which is not a real project.

## Counts

### Evidence

| Source | Count |
|---|---:|
| Available public Go repositories | 2 |
| `.go` files importing gRPC, Kafka, RabbitMQ or NATS in those repositories | 0 |
| `.proto` files in those repositories | 0 |
| Indirect protobuf module entries in those repositories | 1 (`go.mod` only) |
| Go functions in `examples/go/small/d` | 11 (9 top-level, 2 methods) |
| Existing message links in `examples/go/small/d` | 5 (3 `SENDS_TO`, 2 `RECEIVES_FROM`) |
| Negative controls in `examples/go/small/d` | 4 (dynamic topic, missing topic, same method name on project type, unrelated queue-like method) |

### gRPC/protobuf services

All forms have frequency `0 / 0`: not seen in either available public Go
repository, and not present in `examples/go/small/d`. No RPC service or RPC link
is currently produced.

| Form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| `.proto` `service` / `rpc` declarations, including package and streaming modifiers | 0 / 0 | Not read: no `.proto` ending/reader; no RPC node | none |
| Go server registration: `pb.RegisterXServer(grpc.NewServer(), srv)` | 0 / 0 | Ordinary Go call only; no RPC service or serving link | none |
| Go server method: `func (s *XServer) Y(ctx, *pb.Req) (*pb.Resp, error)` | 0 / 0 | Extracted as a normal Go function; not linked to an RPC | none |
| Go client stub: `pb.NewXClient(conn)` then `client.Y(ctx, req)` | 0 / 0 | Ordinary external call only; no client-to-RPC link | none |
| Streaming RPCs: `stream` in proto and generated stream types in Go | 0 / 0 | Not read or linked | none |
| gRPC HTTP gateway option in proto (`google.api.http`) | 0 / 0 | Not read; no HTTP endpoint | none |

Found in the two available repositories: 0 gRPC/protobuf service nodes, 0 RPC
nodes, 0 RPC handler or client links. Missing: all of the above, with real-use
frequency not known until a representative public project is indexed.

### Kafka, RabbitMQ and NATS clients

Frequency is `available public Go repositories / examples/go/small/d positive
sites`.

| Client and form | Frequency | Current coverage | Support folder |
|---|---:|---|---|
| kafka-go `&kafka.Writer{Topic: "orders"}` + `WriteMessages` | 0 / 1 | Covered: `SENDS_TO` topic | `support/go/messaging/kafka-go/` |
| kafka-go `kafka.NewWriter(kafka.WriterConfig{Topic: "orders"})` + `WriteMessages` | 0 / 1 | Covered: `SENDS_TO` topic | `support/go/messaging/kafka-go/` |
| kafka-go `kafka.Message{Topic: "audit"}` on `WriteMessages` | 0 / 1 | Covered: `SENDS_TO` topic | `support/go/messaging/kafka-go/` |
| kafka-go `kafka.NewReader(kafka.ReaderConfig{Topic: "orders"})` + `ReadMessage` | 0 / 1 | Covered: `RECEIVES_FROM` topic | `support/go/messaging/kafka-go/` |
| kafka-go same reader + `FetchMessage` | 0 / 1 | Covered: `RECEIVES_FROM` topic | `support/go/messaging/kafka-go/` |
| RabbitMQ `Publish` / `PublishWithContext` with literal routing key | 0 / 0 | Missing: no Go AMQP rules | none |
| RabbitMQ `Consume` / `ConsumeWithContext` with literal queue | 0 / 0 | Missing: no Go AMQP rules | none |
| NATS core `Publish` / `PublishMsg` with literal subject | 0 / 0 | Missing: no Go NATS rules | none |
| NATS core `Subscribe` / `QueueSubscribe` with literal subject | 0 / 0 | Missing: no Go NATS rules | none |
| NATS JetStream `Publish` / `Subscribe` / `PullSubscribe` | 0 / 0 | Missing: no Go NATS rules | none |
| Sarama producer `SendMessage(&ProducerMessage{Topic: ...})` | 0 / 0 | Missing: no Go Sarama rules | none |
| Sarama consumer `ConsumePartition(topic, ...)` and consumer-group `Consume(ctx, topics, ...)` | 0 / 0 | Missing: no Go Sarama rules | none |
| confluent-kafka-go `Produce(&Message{TopicPartition{Topic: ...}})` | 0 / 0 | Missing: no Go confluent-kafka rules | none |
| confluent-kafka-go `SubscribeTopics([]string{...})` + `ReadMessage` | 0 / 0 | Missing: no Go confluent-kafka rules | none |
| franz-go `ProduceSync(ctx, &kgo.Record{Topic: ...})` | 0 / 0 | Missing: no Go franz-go rules | none |
| franz-go `ConsumeTopics(...)` / `ConsumePartitions(...)` | 0 / 0 | Missing: no Go franz-go rules | none |

The existing fixture correctly rejects its four negative controls: a dynamic
topic, a writer with no topic, a project-defined `WriteMessages` method, and an
unrelated project `send` method. Kafka-go is the only Go messaging client with
a support folder today. There is no RabbitMQ or NATS folder for Go or at the
shared `support/messaging/` level.

## Ranked gaps

Real-use frequency is not known, so this ranking is by boundedness and reuse of
the existing queue engine, not by measured popularity. Re-rank after indexing a
representative public Go gRPC/messaging repository.

1. **RabbitMQ Go default-exchange publish and queue consume.**
   Current support: none. First bounded task: add
   `support/go/messaging/rabbitmq/` (`about.yaml` with `uses: [messaging/rabbitmq]`, `queues.yaml`, `example/`)
   for `github.com/rabbitmq/amqp091-go` and `github.com/streadway/amqp`.
   Map `Publish("", key, ...)` / `PublishWithContext(ctx, "", key, ...)` to send
   using the routing key, and `Consume(queue, ...)` /
   `ConsumeWithContext(ctx, queue, ...)` to receive using the queue. Do not
   guess a destination when the exchange is non-empty or the key/queue is
   dynamic. Proof sketch: fixture publishes to `""`/`orders` and consumes
   `orders` -> `SENDS_TO orders` and `RECEIVES_FROM orders`; non-empty exchange,
   dynamic key, and a project `Publish` method -> no link.
2. **NATS core Go publish and subscribe.**
   Current support: none. First bounded task: add
   `support/go/messaging/nats/` (`about.yaml` with `uses: [messaging/nats]`) for `github.com/nats-io/nats.go`. Map
   `Publish(subject, ...)`, `PublishMsg(msg)` with `Msg.Subject`, `Subscribe`
   and `QueueSubscribe` to the literal subject (queue-group argument is not the
   subject). Proof sketch: fixture publishes and subscribes `orders.created` ->
   send and receive links on one topic; dynamic subject, own `Publish`, and
   JetStream client calls -> no link in this task.
3. **`.proto` service and RPC inventory reader.**
   Current support: none. First bounded task: add a minimal `.proto` reader
   under `src/documents/proto/` and register `.proto`, emitting one RPC node per
   `rpc` inside a `service` with normal name
   `grpc:/<package>.<Service>/<Method>`, and no handler link. Read only package,
   service and rpc declarations; ignore comments, message fields and options.
   Proof sketch: `package shop; service Orders { rpc Get(Req) returns (Resp); }`
   -> `grpc:/shop.Orders/Get`; service without rpc, malformed file, and a
   comment containing `rpc` -> no node.
4. **Go gRPC server registration and handler links.**
   Depends on the RPC node from gap 3. First bounded task: in
   `support/go/rpc/grpc/` plus the Go linker, recognize
   `pb.RegisterXServer(server, srv)` and implementation methods
   `func (s *XServer) Y(...)`; link `Y` to the matching RPC path. Proof sketch:
   generated-style server registers `OrdersServer` and implements `Get` ->
   `Orders.Get -IMPLEMENTS-> grpc:/shop.Orders/Get`; `UnimplementedOrdersServer`,
   unknown service, and a same-named method on a non-server type -> no link.
5. **Go gRPC client stub calls.**
   Depends on gap 3. First bounded task: recognize
   `pb.NewXClient(conn)` followed by `client.Y(ctx, req)` in
   `support/go/rpc/grpc/` and emit a client-to-RPC link using the generated
   client's service name. Proof sketch: `orders := pb.NewOrdersClient(conn);
   orders.Get(ctx, req)` -> caller link to `grpc:/shop.Orders/Get`;
   dynamic/unresolved client, unrelated `Get` method, and streaming call ->
   no link.
6. **NATS JetStream Go publish and consume.**
   Build on gap 2. First bounded task: extend
   `support/go/messaging/nats/` for `js.Publish`, `js.Subscribe`,
   `js.QueueSubscribe` and `js.PullSubscribe` with literal subjects. Proof
   sketch: fixture JetStream publish/subscribe `orders.created` -> one send and
   one receive link; stream/subject created from variables, durable-only pull
   without a literal subject, and core `nc.Publish` unchanged.
7. **Sarama Kafka producer and partition consumer.**
   Current support: none. First bounded task: add
   `support/go/messaging/sarama/` for `github.com/IBM/sarama` and
   `github.com/Shopify/sarama`, covering literal
   `ProducerMessage{Topic: ...}` passed to `SendMessage` and
   `ConsumePartition("orders", ...)`. Proof sketch: fixture sends and consumes
   `orders` -> send and receive links; dynamic topic, project `SendMessage`,
   and unrelated `ProducerMessage` construction -> no link. Consumer-group
   `Consume(ctx, topics, ...)` is a follow-up task.
8. **confluent-kafka-go produce and subscribe.**
   Current support: none. First bounded task: add
   `support/go/messaging/confluent-kafka/` covering `Produce` with a message
   whose `TopicPartition.Topic` resolves to a literal or local constant, and
   `SubscribeTopics([]string{...})` + `ReadMessage`. Proof sketch: fixture
   `topic := "orders"; Produce(&kafka.Message{TopicPartition: kafka.TopicPartition{Topic: &topic}},...)`
   and `SubscribeTopics([]string{"orders"}, nil)` -> send and receive links;
   pointer from function parameter/unknown, empty topic list, own `Produce` ->
   no link.
9. **franz-go produce and consume topics.**
   Current support: none. First bounded task: add
   `support/go/messaging/franz-go/` for
   `github.com/twmb/franz-go/pkg/kgo`, covering
   `ProduceSync(ctx, &kgo.Record{Topic: "orders"})`, `ConsumeTopics("orders")`
   and map-literal `ConsumePartitions(map[string]...{"orders": ...})`. Proof
   sketch: fixture produces and consumes `orders` -> send and receive links;
   dynamic record topic, empty map, and admin/group calls -> no link.
10. **gRPC streaming and HTTP gateway forms.**
    Current support: none. First bounded task after gaps 3-5: recognize
    `stream` on either side of an `rpc` in the proto reader and emit the same
    RPC node with a streaming marker, without inventing HTTP endpoints from
    `google.api.http`. Proof sketch: `rpc Watch(Req) returns (stream Event)` ->
    one RPC node marked streaming; unary unchanged; gateway option alone -> no
    HTTP route. Split gateway-to-HTTP mapping into a later task if real use is
    found.
