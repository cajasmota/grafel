# Depth check: Java Kafka, RabbitMQ and JMS clients (non-Spring)

Checked 2026-12-31. Scope: raw Java/JVM clients for Apache Kafka, Vert.x Kafka,
JMS and RabbitMQ, plus the Kafka Streams API observed beside them. Spring Kafka,
Spring AMQP and Spring JMS are out of scope (covered by the separate Spring
messaging check). Checked read only against the two local public Java corpora:
`spring-petclinic` and `quarkus-quickstarts`; no network was used.

**Evidence limit.** `spring-petclinic` has 0 files matching any raw client below.
`quarkus-quickstarts` is a collection of small quickstart modules and tests, not a
production messaging application. Its main sources contain JMS, Apache Kafka and
Vert.x Kafka; its only RabbitMQ Java-client usage is in one test. Frequency below
therefore means observed sites in this local sample (main / test), not general
Java popularity. Checked-in examples and support examples contain 0 raw forms, so
the fixture column is 0 for every row.

## Commands (every number)

The commands were run from the repository root. `Q` is a read-only local
`quarkus-quickstarts` checkout, `P` a read-only local `spring-petclinic` checkout,
and `T` a temporary directory.

```sh
. tools/env.sh
P=<local spring-petclinic checkout>
Q=<local quarkus-quickstarts checkout>
T=<temp dir>

# Raw client files: output is main then test per pattern, in this order.
git -C "$P" grep -lE 'org\.apache\.kafka\.clients\.(producer|consumer)|com\.rabbitmq\.client|(jakarta|javax)\.jms\.' -- '*.java' | wc -l   # 0
for pat in 'import org\.apache\.kafka\.clients\.(producer|consumer)' 'import (jakarta|javax)\.jms\.' 'import com\.rabbitmq\.client\.' 'import io\.vertx\.(mutiny\.)?kafka\.'; do
  for p in src/main src/test; do git -C "$Q" grep -lE "$pat" -- '*.java' | grep -c "/$p/"; done
done
# Kafka 2 2; JMS 2 0; RabbitMQ 0 1; Vert.x Kafka 2 0
grep -rlE 'org\.apache\.kafka\.clients\.(producer|consumer)|com\.rabbitmq\.client|import (jakarta|javax)\.jms\.' examples support --include='*.java' | wc -l   # 0

# Apache Kafka client forms: each line prints main then test.
for pat in 'new KafkaProducer\s*[<(]' 'new KafkaConsumer\s*[<(]' '\.send\(\s*new ProducerRecord' '(quoteConsumer|weatherStationsConsumer|consumer)\.subscribe\(' '(quoteConsumer|weatherStationsConsumer|consumer)\.poll\('; do
  for p in src/main src/test; do git -C "$Q" grep -nE "$pat" -- '*.java' | grep -v 'VertxKafkaEndpoint' | grep -c "/$p/"; done
done
# new KafkaProducer 1 3; new KafkaConsumer 1 2; send(ProducerRecord) 1 4; subscribe 1 2; poll 1 2
git -C "$Q" grep -nE 'new ProducerRecord' -- '*.java'   # 5: 1 main constant, 1 test literal, 3 test static-import constants

# Vert.x Kafka forms (all main; 0 test).
git -C "$Q" grep -nE 'KafkaProducer\.create' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'KafkaConsumer\.create' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'producer\.send\(KafkaProducerRecord\.create' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'consumer\.subscribe\(' -- 'kafka-bare-quickstart/src/main/java/org/acme/kafka/VertxKafkaEndpoint.java' | wc -l   # 1
git -C "$Q" grep -nE 'consumer\.toMulti\(' -- 'kafka-bare-quickstart/src/main/java/org/acme/kafka/VertxKafkaEndpoint.java' | wc -l   # 1

# JMS forms (all main; 0 test).
git -C "$Q" grep -nE '^[[:space:]]*ConnectionFactory connectionFactory;' -- '*.java' | wc -l   # 2
git -C "$Q" grep -nE 'createContext\(' -- '*.java' | wc -l   # 2
git -C "$Q" grep -nE 'createQueue\("prices"\)' -- '*.java' | wc -l   # 2
git -C "$Q" grep -nE 'createProducer\(' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'createConsumer\(' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'context\.createProducer\(\)\.send\(' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'consumer\.receive\(' -- '*.java' | wc -l   # 1
git -C "$Q" grep -nE 'setMessageListener|MessageListener' -- '*.java' | wc -l   # 0

# RabbitMQ Java client forms (all test; 0 main).
for pat in 'new ConnectionFactory' 'newConnection\(' 'createChannel\(' 'exchangeDeclare\(' 'queueDeclare\(' 'queueBind\(' 'basicConsume\(' 'basicPublish\('; do
  git -C "$Q" grep -nE "$pat" -- '*.java' | grep -c '/src/test/'
done
# 1 1 1 1 1 1 1 1

# Kafka Streams forms (main; test driver calls are test only).
git -C "$Q" grep -nE '\.globalTable\(|builder\.stream\(|\.to\(' -- 'kafka-streams-quickstart/aggregator/src/main/java/org/acme/kafka/streams/aggregator/streams/TopologyProducer.java' | wc -l   # 3 (1 each)
git -C "$Q" grep -nE 'createInputTopic\(|createOutputTopic\(' -- '*.java' | wc -l   # 3 (test driver)

GRAFEL_METRICS=0 ./grafel index "$Q" "$T/q"
# 703 files, 1453 functions, 3578 calls; docs, java, typescript
sqlite3 "$T/q/graph.db" "select count(*) from node where kind=8;"   # 12 MessageTopic nodes
sqlite3 "$T/q/graph.db" "select extra,count(*) from node where kind=8 group by extra order by extra;"
# reactive-messaging-consumer|4, reactive-messaging-emitter|2, reactive-messaging-producer|6
sqlite3 "$T/q/graph.db" "select l.kind,count(*) from link l join node d on d.id=l.dst where d.kind=8 group by l.kind order by l.kind;"
# 7|16 (SUBSCRIBES_TO), 8|18 (PUBLISHES_TO); all 34 links are from reactive-messaging-*
```

Counted by reading the matching sources without a command: the topic expression
of each `ProducerRecord` (1 same-class constant, 1 literal, 3 static-imported
constants); the RabbitMQ `basicPublish` arguments (literal exchange
`"quote-requests"`, dynamic routing key `quoteId`); the RabbitMQ queue variable
(from `queueDeclare("quotes", ...).getQueue()`); and the fact that the existing
12 topic nodes include names such as `prices`, `quote-requests` and `quotes` from
MicroProfile Reactive Messaging in other modules, not from the raw clients.

## Counts

### Coverage summary

No raw Kafka, JMS or RabbitMQ client form is covered today: there is no
`support/jvm/messaging/` folder, no `support/jvm/jakarta/messaging/` folder, and no Java
JMS/RabbitMQ/Kafka client entry in `rules/needs/queues.json`. Every raw client
produces only ordinary imports, types and calls; 0 raw message links exist in the
`quarkus-quickstarts` graph. The 12 `SCOPE.MessageTopic` nodes and 34 message
links that do exist are all tagged `reactive-messaging-*` from
`support/jvm/microprofile/reactive-messaging/`.

| Client / spec | Files (main / test) | Producer sites (main / test) | Consumer/listener sites (main / test) | Raw message links found | Current support folder |
|---|---:|---:|---:|---:|---|
| Apache Kafka client (`org.apache.kafka.clients.*`) | 2 / 2 | 1 / 4 `send(ProducerRecord)` | 1 / 2 `subscribe`, 1 / 2 `poll` | 0 | none |
| Vert.x Kafka client (`io.vertx.kafka.*`) | 2 / 0 | 1 / 0 `send(KafkaProducerRecord)` | 1 / 0 `subscribe`, 1 / 0 `toMulti` | 0 | none |
| JMS (`jakarta.jms` / `javax.jms`) | 2 / 0 | 1 / 0 `JMSProducer.send` | 1 / 0 `JMSConsumer.receive` | 0 | none |
| RabbitMQ Java client (`com.rabbitmq.client.*`) | 0 / 1 | 0 / 1 `basicPublish` | 0 / 1 `basicConsume` | 0 | none |
| Kafka Streams (`org.apache.kafka.streams.*`) | 1 / 0 | 1 / 0 `to` | 2 / 0 `stream`, `globalTable` | 0 | none |

Covered related forms (not raw clients, listed so their folders are not confused
with raw coverage): `support/jvm/spring/kafka/` and `support/jvm/spring/amqp/`
(Spring annotations/templates), `support/jvm/spring/jms/` does not exist, and
`support/jvm/microprofile/reactive-messaging/` (the 12 topics/34 links observed in
`quarkus-quickstarts`). `spring-petclinic` has 0 Spring or raw messaging forms.

### Apache Kafka producer/consumer client

| Form | Frequency (main / test / fixtures) | Current coverage | Support folder | Candidate folder |
|---|---:|---|---|---|
| `new KafkaProducer<>(...)` | 1 / 3 / 0 | Missing: constructor/type only, no producer instance kind | none | `support/jvm/messaging/kafka/` |
| `KafkaProducer.send(new ProducerRecord<>(topic, ...))` with literal or constant topic | 1 / 4 / 0 | Missing: 0 `SENDS_TO` links; topic sources are 1 same-class constant, 1 literal, 3 static-import constants | none | `support/jvm/messaging/kafka/` |
| `KafkaProducer.send` with dynamic topic / unresolved `ProducerRecord` | 0 / 0 / 0 | Missing: should stay unlinked | none | `support/jvm/messaging/kafka/` |
| `new KafkaConsumer<>(...)` | 1 / 2 / 0 | Missing: constructor/type only, no consumer instance kind | none | `support/jvm/messaging/kafka/` |
| `KafkaConsumer.subscribe(Collections.singleton(topic))` / `singletonList(topic)` | 1 / 2 / 0 | Missing: 0 `RECEIVES_FROM` links | none | `support/jvm/messaging/kafka/` |
| `KafkaConsumer.poll(Duration)` | 1 / 2 / 0 | Missing: no link to the subscribed topic | none | `support/jvm/messaging/kafka/` |
| `KafkaConsumer.assign(TopicPartition)`, `subscribe(Pattern)`, `ConsumerRebalanceListener` | 0 / 0 / 0 | Missing: not observed in sample | none | `support/jvm/messaging/kafka/` |
| `KafkaProjectTest` lookalike: project `KafkaProducer`/`KafkaConsumer` or same-named methods | 0 / 0 / 0 | Missing: no guard needed yet; rule must require imported library types | none | `support/jvm/messaging/kafka/` example |

The 5 `ProducerRecord` sites resolve to topics `hello` (main, `KafkaEndpoint.TOPIC`),
`quote-requests` (test, literal), `weather-stations` (test, `WEATHER_STATIONS_TOPIC`)
and `temperature-values` (test, twice, `TEMPERATURE_VALUES_TOPIC`). The consumers
subscribe to `hello` (main), `quotes` (test) and `temperatures-aggregated` (test).
Admin calls (`KafkaAdminClient.create`, `AdminClient.listTopics`) occur in the two
main `kafka-bare-quickstart` files; they configure or list topics and are not
counted as producer/consumer operations.

### Vert.x Kafka client

| Form | Frequency (main / test / fixtures) | Current coverage | Support folder | Candidate folder |
|---|---:|---|---|---|
| `KafkaProducer.create(vertx, ...)` | 1 / 0 / 0 | Missing: ordinary call/type only | none | `support/jvm/vertx/kafka/` |
| `producer.send(KafkaProducerRecord.create(TOPIC, ...))` with constant `TOPIC = "hello-vertx"` | 1 / 0 / 0 | Missing: 0 `SENDS_TO` links | none | `support/jvm/vertx/kafka/` |
| `KafkaConsumer.create(vertx, ...)` | 1 / 0 / 0 | Missing: ordinary call/type only | none | `support/jvm/vertx/kafka/` |
| `consumer.subscribe(Collections.singleton(TOPIC))` | 1 / 0 / 0 | Missing: 0 `RECEIVES_FROM` links | none | `support/jvm/vertx/kafka/` |
| `consumer.toMulti()` then reactive `subscribe().with(...)` | 1 / 1 / 0 | Missing: no link to the subscribed topic | none | `support/jvm/vertx/kafka/` |
| `KafkaAdminClient.create` / `admin.listTopics` | 1 / 0 / 0 | Admin only, not counted as a destination operation | none | not in first task |

This is a different client library from `org.apache.kafka.clients` even though the
simple class names `KafkaProducer` and `KafkaConsumer` are the same; folder and
import must keep them apart. A project class with those simple names is a
lookalike and must not link.

### JMS (`jakarta.jms` and `javax.jms`)

| Form | Frequency (main / test / fixtures) | Current coverage | Support folder | Candidate folder |
|---|---:|---|---|---|
| `ConnectionFactory` injected field | 2 / 0 / 0 | Missing: field/type only | none | `support/jvm/jakarta/messaging/` |
| `connectionFactory.createContext(...)` | 2 / 0 / 0 | Missing: ordinary call only | none | `support/jvm/jakarta/messaging/` |
| `context.createQueue("prices")` with literal queue | 2 / 0 / 0 | Missing: 0 destination links | none | `support/jvm/jakarta/messaging/` |
| `context.createProducer().send(context.createQueue("prices"), body)` | 1 / 0 / 0 | Missing: 0 `SENDS_TO` links | none | `support/jvm/jakarta/messaging/` |
| `context.createConsumer(context.createQueue("prices"))` | 1 / 0 / 0 | Missing: 0 consumer link | none | `support/jvm/jakarta/messaging/` |
| `JMSConsumer.receive()` | 1 / 0 / 0 | Missing: 0 `RECEIVES_FROM` links | none | `support/jvm/jakarta/messaging/` |
| `JMSConsumer.setMessageListener(...)` / `MessageListener` callback | 0 / 0 / 0 | Missing: not observed | none | `support/jvm/jakarta/messaging/` |
| Classic JMS 1.1 `Session` / `MessageProducer` / `MessageConsumer` forms | 0 / 0 / 0 | Missing: not observed | none | `support/jvm/jakarta/messaging/` |
| Spring `@JmsListener`, `JmsTemplate`, `JmsMessagingTemplate` | 0 / 0 / 0 | Out of scope here; separate Spring messaging check | `support/jvm/spring/jms/` does not exist | not this check |

The two JMS main files both use `jakarta.jms` (no `javax.jms` observed); the spec
folder must own both package names per the support-folder rule. Producer and
consumer both use the same literal queue `"prices"`; the expected output is one
shared topic node and a producer link plus a consumer link, not two unrelated
nodes.

### RabbitMQ Java client (`com.rabbitmq.client.*`)

All observed occurrences are in
`rabbitmq-quickstart/rabbitmq-quickstart-processor/src/test/java/org/acme/rabbitmq/processor/QuoteProcessorTest.java`;
main sources use MicroProfile Reactive Messaging instead. The queue engine already
skips test files (`needs_is_test` in `src/systems/values/needs/needs.blood`), so a
raw RabbitMQ rule added today would still produce 0 links in this public project;
a main-source support example is required to prove it.

| Form | Frequency (main / test / fixtures) | Current coverage | Support folder | Candidate folder |
|---|---:|---|---|---|
| `new ConnectionFactory()` | 0 / 1 / 0 | Missing: ordinary constructor/type only | none | `support/jvm/messaging/rabbitmq/` |
| `connectionFactory.newConnection()` | 0 / 1 / 0 | Missing: ordinary call only | none | `support/jvm/messaging/rabbitmq/` |
| `connection.createChannel()` | 0 / 1 / 0 | Missing: ordinary call only | none | `support/jvm/messaging/rabbitmq/` |
| `channel.exchangeDeclare("quotes", TOPIC, ...)` | 0 / 1 / 0 | Missing: exchange declaration only, no message link expected | none | `support/jvm/messaging/rabbitmq/` |
| `channel.queueDeclare("quotes", ...)` | 0 / 1 / 0 | Missing: queue setup only, no message link expected | none | `support/jvm/messaging/rabbitmq/` |
| `channel.queueBind(queue, "quotes", "#")` | 0 / 1 / 0 | Missing: binding setup only, no message link expected | none | `support/jvm/messaging/rabbitmq/` |
| `channel.basicPublish("quote-requests", quoteId, props, body)` | 0 / 1 / 0 | Missing: exchange literal, routing key dynamic; must not guess a destination | none | `support/jvm/messaging/rabbitmq/` |
| `channel.basicConsume(queue, true, deliverCallback, tag -> {})` | 0 / 1 / 0 | Missing: `queue` comes from `queueDeclare("quotes", ...).getQueue()`; 0 `RECEIVES_FROM` links | none | `support/jvm/messaging/rabbitmq/` |
| `basicGet`, `DefaultConsumer`, `MessageListener`, `basicAck`/`basicNack` | 0 / 0 / 0 | Missing: not observed | none | `support/jvm/messaging/rabbitmq/` |

### Kafka Streams

| Form | Frequency (main / test / fixtures) | Current coverage | Support folder | Candidate folder |
|---|---:|---|---|---|
| `StreamsBuilder.globalTable("weather-stations", ...)` | 1 / 0 / 0 | Missing: no topic link | none | `support/jvm/messaging/kafka-streams/` |
| `StreamsBuilder.stream("temperature-values", ...)` | 1 / 0 / 0 | Missing: no topic link | none | `support/jvm/messaging/kafka-streams/` |
| `KStream.to("temperatures-aggregated", ...)` | 1 / 0 / 0 | Missing: no topic link | none | `support/jvm/messaging/kafka-streams/` |
| `TopologyTestDriver.createInputTopic` / `createOutputTopic` | 0 / 3 / 0 | Test driver only; not a production destination operation | none | not in first task |
| Kafka Streams `InteractiveQueries` store lookups / `KafkaStreams` state | 1 / 0 / 0 | Store queries, not topic destination operations | none | not in first task |

All three topic names are same-class `static final String` constants in
`TopologyProducer`. Kafka Streams is listed separately because it is a stream
processing API, not the raw producer/consumer client, but it uses the same Kafka
topic nodes and appears in main sources.

## Ranked gaps

Ranking rule: observed main-source surface and boundedness first, then main source
with another client library, then test-only evidence. No raw form is covered, so
wrong-link risk is currently 0; the proof sketches below include the negative
cases that must stay at 0.

1. **Apache Kafka raw producer/consumer literals and constants** — frequency 5
   `send(new ProducerRecord<>(...))` sites (1 main / 4 test), 3 `subscribe` and 3
   `poll` sites (1 main / 2 test each), in 2 main and 2 test files. Current support
   folder: none.
   **First bounded task candidate:** add
   `support/jvm/messaging/kafka/` (`about.yaml` with packages
   `org.apache.kafka.clients.producer`, `org.apache.kafka.clients.consumer`,
   `uses: [messaging/kafka]`; `queues.yaml`; `example/` with `expected/`). Reuse
   the existing queue engine for literal/constant constructor and method
   destinations. If the follower cannot read `new ProducerRecord<>(topic, ...)` as
   the argument of `send` or `Collections.singleton(topic)` as the argument of
   `subscribe` without a small shared change, include that bounded argument read
   in the task; do not add framework names to `src/`.
   **Proof sketch:** a main-source support example has
   `new KafkaProducer<String,String>(...)`, `producer.send(new ProducerRecord<>("orders", id, body))`,
   `static final String TOPIC = "orders.created"` plus `new ProducerRecord<>(TOPIC, ...)`,
   and `consumer.subscribe(Collections.singleton("orders"))` with `consumer.poll(...)`.
   Expected graph: `SENDS_TO orders`, `SENDS_TO orders.created`,
   `RECEIVES_FROM orders` on shared topic nodes. Must not link: dynamic
   `new ProducerRecord<>(topicVar, ...)`, dynamic `Collections.singleton(topicVar)`,
   a project `KafkaProducer`/`KafkaConsumer` with the same method names, a
   non-Kafka `Record` class, and a `poll` call with no known subscription. Run the
   new example and the public index; the public `KafkaEndpoint` adds links for
   `hello` (main). Test-file sites remain unlinked because queue links skip tests;
   do not weaken that rule in this task.

2. **JMS `JMSContext` queue producer/consumer** — frequency 1 producer send and 1
   consumer receive in 2 main files, with 2 `createContext`, 2 literal
   `createQueue("prices")`, 1 `createProducer` and 1 `createConsumer` sites. Current
   support folder: none (`support/jvm/jakarta/messaging/` does not exist).
   **First bounded task candidate:** add `support/jvm/jakarta/messaging/`
   (`about.yaml` with packages `[jakarta.jms, javax.jms]`, `type: messaging`,
   `uses: []`; `queues.yaml`; `example/`). Because `queues.yaml` currently accepts
   one module per folder but this one spec folder owns both package names, allow
   the queue table to map both roots to one kind in the same bounded task instead
   of splitting into two folders. Map `JMSProducer.send(destination, body)` to
   send and `JMSConsumer.receive()` / `createConsumer(destination)` with the
   consumer's destination to receive; follow a literal `context.createQueue("prices")`
   through the local context/consumer/producer. Do not infer direction from
   `createQueue` alone.
   **Proof sketch:** main-source example with the observed shape:
   `context.createProducer().send(context.createQueue("prices"), body)` and
   `JMSConsumer c = context.createConsumer(context.createQueue("prices")); c.receive();`.
   Expected graph: one shared topic `prices` with `SENDS_TO` from the producer
   method and `RECEIVES_FROM` from the consumer method. Must not link:
   `context.createQueue(dynamicName)`, `receive()` on a consumer whose destination
   is unknown, a `javax.jms` lookalike class in a project package, Spring
   `@JmsListener`/`JmsTemplate` (separate folder), and a `createQueue` call that is
   never sent or consumed. Run the support example and rerun the public
   `quarkus-quickstarts` index for the two main JMS files (`prices`).

3. **Vert.x Kafka producer/consumer constants** — frequency 1 `KafkaProducer.create`,
   1 `producer.send(KafkaProducerRecord.create(TOPIC, ...))`, 1
   `KafkaConsumer.create`, 1 `consumer.subscribe(...)` and 1 `consumer.toMulti()`
   in 2 main files (0 test). Current support folder: none.
   **First bounded task candidate:** add
   `support/jvm/vertx/kafka/` (`about.yaml` with packages
   `io.vertx.kafka`, `io.vertx.mutiny.kafka`, `uses: [messaging/kafka]`;
   `queues.yaml`; `example/`). Match `KafkaProducerRecord.create(topic, ...)` sent
   by `KafkaProducer.send` for send, and `KafkaConsumer.subscribe` plus the
   `toMulti` stream consumer on the same consumer for receive; use the imported
   Vert.x package, not the simple class name, so Apache Kafka and project lookalikes
   stay separate.
   **Proof sketch:** main-source example with `KafkaProducer.create(vertx, ...)`,
   `producer.send(KafkaProducerRecord.create("orders", ...))` and
   `consumer.subscribe(Collections.singleton("orders.vertx"))` plus
   `consumer.toMulti()`. Expected graph: `SENDS_TO orders` and
   `RECEIVES_FROM orders.vertx` on shared topics; the constant `TOPIC = "hello-vertx"`
   in `VertxKafkaEndpoint` resolves to `SENDS_TO/RECEIVES_FROM hello-vertx` after
   the public index. Must not link: dynamic record topic, dynamic subscription
   collection, project `KafkaProducer`/`KafkaConsumer` classes, producer-only
   admin `listTopics`, and a consumer `toMulti` with no known subscription. Run the
   new example and the public index.

4. **RabbitMQ Java client publish/consume** — frequency 1 `basicPublish` and 1
   `basicConsume` in 1 test file (0 main), plus connection and exchange/queue setup
   calls in the same test. Current support folder: none.
   **First bounded task candidate:** add
   `support/jvm/messaging/rabbitmq/` (`about.yaml` with
   `com.rabbitmq.client`, `uses: [messaging/rabbitmq]`; `queues.yaml`; `example/`
   in main sources because queue links skip test files). Map
   `Channel.basicPublish(exchange, routingKey, props, body)` to send using only a
   literal routing key (or follow a local constant), not the exchange argument;
   map `Channel.basicConsume(queue, ...)` to receive from a literal queue or a
   local queue declared with a literal name (`queueDeclare(name, ...).getQueue()`
   or the `String queue` local). Keep `exchangeDeclare`, `queueDeclare`,
   `queueBind` as setup with no producer/consumer link by themselves.
   **Proof sketch:** main-source example:
   `channel.basicPublish("", "orders", props, body)` -> `SENDS_TO orders`;
   `String q = channel.queueDeclare("audit", true, false, false, Map.of()).getQueue();
   channel.basicConsume(q, true, callback, tag -> {})` -> `RECEIVES_FROM audit`.
   Also include the observed test shape `channel.basicPublish("quote-requests",
   quoteId, props, body)` and `channel.basicConsume(queue, ...)` with `queue` from
   `queueDeclare("quotes", ...)` as positive/negative checks: the dynamic
   `quoteId` routing key gives no send link; the `quotes` queue local gives
   `RECEIVES_FROM quotes` only if the local is followed. Must not link:
   `basicPublish("exchange", dynamicKey, ...)`, `basicPublish("", dynamicKey, ...)`,
   `basicConsume(dynamicQueue, ...)`, standalone exchange/queue declarations, a
   project `Channel`/`ConnectionFactory` with the same methods, and Spring
   `@RabbitListener`/`RabbitTemplate`. The public `quarkus-quickstarts` RabbitMQ
   test stays at 0 raw links because queue facts from test files are skipped, so
   the main support example is the proof; record that limit rather than changing
   test inclusion here.

5. **Kafka Streams topology topics** — frequency 1 `globalTable`, 1 `stream` and 1
   `to` in 1 main file (all with same-class constants), plus 3 test-driver topic
   calls. Current support folder: none.
   **First bounded task candidate:** add
   `support/jvm/messaging/kafka-streams/` (`about.yaml` with
   `org.apache.kafka.streams`, `uses: [messaging/kafka]`; `library.yaml` only if
   the chained `KStream` receiver needs its result type; `rules.yaml`; `example/`).
   Read the literal/constant first topic argument of `StreamsBuilder.stream` and
   `globalTable` as a consumer/subscription, and of `KStream.to` as a
   producer/publication, using shared topic nodes. Leave the test driver
   (`createInputTopic`, `createOutputTopic`), state stores, and `InteractiveQueries`
   out of the first task; they are test or store operations, not application
   producer/consumer edges.
   **Proof sketch:** main-source example with
   `builder.globalTable("weather-stations", ...)`, `builder.stream("temperature-values", ...)`
   and `.to("temperatures-aggregated", ...)`. Expected graph: one shared topic for
   each name with a subscription link from the enclosing function for `stream` and
   `globalTable`, and a publication link for `to`; the public `TopologyProducer`
   becomes the same three links for `weather-stations`, `temperature-values` and
   `temperatures-aggregated`. Must not link: dynamic topic argument, a project
   `StreamsBuilder`/`KStream` lookalike, test-driver topic calls, and store names
   (`WEATHER_STATIONS_STORE`) even though they are constants. Run the new example
   and the public index.

## Open

- The sample is one small quickstart repository plus one zero-hit repository;
  production frequency for all raw forms is not known until a larger public Java
  Kafka/RabbitMQ/JMS project is indexed and these commands are repeated. Rank 1
  is the largest observed surface; ranks 4 and 5 are lower confidence because
  RabbitMQ is test-only and Kafka Streams is not the raw client API.
- RabbitMQ Java-client production frequency is 0 in main sources; the queue engine
  intentionally skips test files, so an implementation task needs a main-source
  support example and cannot use the existing quickstart test as its graph proof.
- No `javax.jms` occurrence was observed; the JMS candidate must still own the
  `javax.jms` name in the same folder as `jakarta.jms`, which requires either a
  small shared queue-module extension or an explicit rule-table path rather than
  two duplicate folders.
- Admin/configuration calls (`KafkaAdminClient`, `AdminClient.listTopics`,
  `KafkaAdminClient`/Vert.x admin, RabbitMQ exchange/queue declarations) were not
  counted as producer/consumer links. They can still be listed as setup-existing
  calls, but making topic nodes from declarations alone would be a different task.
- `examples/` and `support/` have no raw Java messaging client fixture yet; the
  fixture frequency for every row is 0. Adding the first support example is part
  of each bounded candidate above, not part of this check.
