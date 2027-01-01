# Check on Python Kafka, RabbitMQ and NATS clients: producers, consumers and auth

Checked 2026-12-31. Scope: Python Kafka, RabbitMQ and NATS producer, consumer
and authentication forms. Celery tasks, chains and beat schedules are covered by
`docs/plan/checks/python/celery.md` and are not counted as broker clients here.

**Evidence limit.** The local public corpora contain two Python web projects
(`full-stack-fastapi-template` and `flask-realworld-example-app`); neither
imports a Kafka, RabbitMQ or NATS client. No other public Python messaging
project is available and no network was used. The checked-in Python corpus is
215 files under `examples/` and `support/python/`. Only one imports a client:
`examples/readme-topic/notifier/invoices.py` imports `confluent_kafka.Consumer`
and calls `subscribe(topics=["invoices.created"])`, giving one positive
`RECEIVES_FROM` link in `examples/readme-topic/expected/graph.txt`. The three
Python client support folders declare six queue methods in `queues.yaml` and have
no `example/` folder of their own. Frequency columns therefore count checked-in
fixture occurrences; real-project frequency is not known, and `0 / 0` means
absent from these fixtures and from the public projects, not absent from real
code.

A throwaway probe outside the corpus confirmed that the confluent-kafka,
kafka-python and pika method rules produce links when the receiver resolves to
the client. It also showed `basic_publish(exchange="shop", routing_key="x", ...)`
still creates a link to `x`; that is recorded as a coverage defect below, not as
a fixture frequency.

## Commands used

```sh
. tools/env.sh
find examples support/python -name '*.py' | wc -l                                  # 215
grep -rnE '^\s*(from|import)\s+(confluent_kafka|kafka|pika|aio_pika|aiokafka|nats|kombu)\b' examples support/python --include='*.py'
# 1: examples/readme-topic/notifier/invoices.py:1 from confluent_kafka import Consumer
CORPORA=<local public corpora>
grep -rnE '^\s*(from|import)\s+(confluent_kafka|kafka|pika|aio_pika|aiokafka|nats|kombu)\b' "$CORPORA" --include='*.py' | wc -l  # 0
grep -rn '\.subscribe(' examples support/python --include='*.py' | wc -l          # 1
grep -c 'RECEIVES_FROM-> invoices.created' examples/readme-topic/expected/graph.txt  # 1
grep -rnE 'basic_publish|basic_consume|\.produce\(|PlainCredentials|ConnectionParameters|security_protocol|sasl_mechanism|security\.protocol|sasl\.mechanism|nats\.connect|connect_robust|AIOKafka|declare_queue' examples support/python --include='*.py' | wc -l  # 0
find support/python/messaging -maxdepth 2 -name queues.yaml | sort                # confluent-kafka, kafka, pika
grep -c 'method:' support/python/messaging/{confluent-kafka,kafka,pika}/queues.yaml  # 2 each
find support/python/messaging/{confluent-kafka,kafka,pika} -maxdepth 1 -name example -type d | wc -l  # 0
```

## Counts

### Evidence

| Source | Count |
|---|---:|
| Checked-in Python files scanned | 215 |
| Public Python projects in local corpora | 2 |
| Client import sites in public projects | 0 |
| Client import sites in checked-in fixtures | 1 (`confluent_kafka`) |
| Python client support folders | 3 (`confluent-kafka`, `kafka`, `pika`) |
| Declared queue methods in those folders | 6 (2 each) |
| Support `example/` folders in those clients | 0 |
| Positive producer/consumer links in checked-in examples | 1 (`RECEIVES_FROM invoices.created`) |
| Auth setting occurrences in checked-in client fixtures | 0 |

### Kafka

| Client and form | Frequency (fixture / public) | Current coverage | Support folder |
|---|---:|---|---|
| `confluent_kafka` import and `Consumer({"group.id": ...})` constructor | 1 / 0 | Import and outside call only; config dict is ignored, no client or auth fact | `support/python/messaging/confluent-kafka/` |
| `confluent_kafka` `Producer.produce("orders", ...)` / `produce(topic="orders", ...)` | 0 / 0 | Covered by queue table: `send` using `arg0` or `kw:topic`; no checked-in example | `support/python/messaging/confluent-kafka/` |
| `confluent_kafka` `Consumer.subscribe(["orders"])` / `subscribe(topics=["orders"])`, list members | 1 / 0 | Covered: `receive` using `arg0` or `kw:topics`; positive fixture gives `RECEIVES_FROM invoices.created` | `support/python/messaging/confluent-kafka/` |
| `confluent_kafka` `Consumer.assign([TopicPartition("orders", 0)])` | 0 / 0 | Missing: `assign` is not in the queue table | none for this form |
| kafka-python `KafkaProducer.send("orders", ...)` / `send(topic="orders", ...)` | 0 / 0 | Covered by queue table: `send` using `kw:topic` or `arg0`; no checked-in example | `support/python/messaging/kafka/` |
| kafka-python `KafkaConsumer.subscribe(topics=["orders"])` / `subscribe(["orders"])` | 0 / 0 | Covered: `receive` using `kw:topics`, `arg0` or `arg0.topics`; no checked-in example | `support/python/messaging/kafka/` |
| kafka-python `KafkaConsumer("orders", ...)` constructor topics | 0 / 0 | Missing: no `new` entry for `KafkaConsumer` | none for this form |
| kafka-python `KafkaConsumer.assign([TopicPartition("orders", 0)])` | 0 / 0 | Missing: `assign` is not in the queue table | none for this form |
| `aiokafka` `AIOKafkaProducer.send` / `send_and_wait`, `AIOKafkaConsumer(...)` / `subscribe` | 0 / 0 | Missing: module `aiokafka` is absent from the queue table | none |
| Kafka auth configurations: confluent-kafka dict keys `security.protocol`, `sasl.mechanism`, username/password presence, `ssl.ca.location`; kafka-python and aiokafka kwargs `security_protocol`, `sasl_mechanism`, username/password presence, SSL options | 0 / 0 | Missing: only queue names are read; no auth or credential-presence fact. Secrets are not stored today only because these configs are not read | none for auth (client folders cover queue names only) |

### RabbitMQ

| Client and form | Frequency (fixture / public) | Current coverage | Support folder |
|---|---:|---|---|
| pika `BlockingConnection(ConnectionParameters(...))` and channel creation | 0 / 0 | Import and outside calls only; no connection or auth fact | none for connections (pika folder covers queue methods only) |
| pika `channel.basic_publish(exchange="", routing_key="orders", body=...)` | 0 / 0 | Declared `send` using `kw:routing_key` or `arg1`. Works when the receiver resolves to a pika channel (constructed or typed); an untyped parameter gives no link. Non-empty exchange is ignored, so it still links `routing_key` as a queue, which is wrong for routed exchanges | `support/python/messaging/pika/` |
| pika `channel.basic_consume(queue="orders", on_message_callback=cb)` | 0 / 0 | Declared `receive` using `kw:queue` or `arg0` and handler `kw:on_message_callback` or `arg1`; same receiver resolution limit as publish; no checked-in example | `support/python/messaging/pika/` |
| pika auth `PlainCredentials`, `ConnectionParameters`, `URLParameters` | 0 / 0 | Missing: no auth or credential-presence fact | none for auth |
| aio-pika `connect_robust`, `default_exchange.publish(Message(...), routing_key="orders")`, `declare_queue("orders")` + `queue.consume(cb)`, `Queue("orders")` | 0 / 0 | Missing: module `aio_pika` is absent from the queue table | none |
| aio-pika auth AMQP URL, `login`/`password`, TLS options | 0 / 0 | Missing: no folder or auth fact | none |
| kombu `Producer.publish(... routing_key="orders")`, `Consumer(queues=[Queue("orders")], callbacks=...)`, broker connection | 0 / 0 | Missing: module `kombu` is absent from the queue table | none |
| kombu auth broker URL and connection credentials | 0 / 0 | Missing: no folder or auth fact | none |

### NATS

| Client and form | Frequency (fixture / public) | Current coverage | Support folder |
|---|---:|---|---|
| `nats` import, `nats.connect(...)`, core `nc.publish(subject, ...)` / `nc.publish_request(...)` | 0 / 0 | Missing: module `nats` is absent from the queue table | none |
| core `nc.subscribe(subject, cb)` / `nc.queue_subscribe(subject, queue, cb)` | 0 / 0 | Missing | none |
| JetStream `js.publish(subject, ...)`, `js.subscribe(subject, ...)`, `js.pull_subscribe(subject, durable=...)` | 0 / 0 | Missing | none |
| NATS auth `nats://user:pass@host`, `connect(user=..., password=...)`, `token`, `nkeys_seed`, `credentials`, `tls` | 0 / 0 | Missing | none |

### Coverage summary

| Client family | Support folders | Declared queue methods | Checked-in positive links | Public sites |
|---|---|---:|---:|---:|
| Kafka | `confluent-kafka`, `kafka` | 4 | 1 (confluent-kafka subscribe) | 0 |
| RabbitMQ | `pika` | 2 | 0 | 0 |
| NATS | none | 0 | 0 | 0 |

## Ranked gaps

Real-use frequency is not known, so ranking uses coverage gap, boundedness and
reuse of the existing queue engine, not measured popularity. Every gap below has
frequency `0 / 0` (checked-in fixtures / public project sites) because the only
positive fixture is confluent-kafka subscribe and the public projects have no
client imports. Re-rank after indexing a representative public Python messaging
repository.

1. **NATS core producer and consumer.**
   Frequency `0 / 0`; current support: none. First bounded task: add
   `support/python/messaging/nats/` (`about.yaml`, `queues.yaml`, `example/`) for
   `nats-py` (`nats`). Map `publish(subject, ...)` to send using `arg0` or
   `kw:subject`, and `subscribe(subject, queue="", cb=...)` /
   `queue_subscribe(subject, queue, cb)` to receive using `arg0` or `kw:subject`
   and handler `kw:cb` or `arg2` (arg1 is the queue group in both, never the
   handler or subject; the signature is from nats-py API documentation, with no
   checked-in nats-py tree to probe). Proof sketch: fixture
   `nc.publish("orders.created", b"x"); nc.subscribe("orders.created", cb=cb); nc.queue_subscribe("orders.created", "workers", cb)`
   -> one send link and one receive link on `orders.created`. Dynamic subject,
   own `Publish` method, and JetStream calls -> no link in this task.

2. **aiokafka producer and consumer.**
   Frequency `0 / 0`; current support: none. First bounded task: add
   `support/python/messaging/aiokafka/` (`about.yaml`, `queues.yaml`, `example/`)
   for `aiokafka`. Map `send` and `send_and_wait` to send using `arg0` or
   `kw:topic`, and `subscribe` to receive using `kw:topics`, `arg0` or
   `arg0.topics`; cover `AIOKafkaConsumer` topic constructor form as a `new`
   entry if its first topic is literal. Proof sketch: fixture
   `producer = AIOKafkaProducer(bootstrap_servers="localhost:9092"); await producer.send_and_wait("orders", b"x")`
   and `consumer = AIOKafkaConsumer(bootstrap_servers="localhost:9092"); await consumer.subscribe(["orders"])`
   -> send and receive links on `orders`. Dynamic topic, own `send`, and
   kafka-python calls unchanged.

3. **NATS JetStream producer and consumer.**
   Frequency `0 / 0`; current support: none. First bounded task: after gap 1,
   extend `support/python/messaging/nats/queues.yaml` for `js.publish(subject, ...)`,
   `js.subscribe(subject, ...)`, and `js.pull_subscribe(subject, durable=...)`,
   all taking the literal subject from `arg0` or `kw:subject`. Proof sketch:
   fixture JetStream publish and subscribe on `orders.created` -> one send link
   and one receive link; stream name, durable name and delivered queue group are
   not subjects; variable subject, durable-only pull and unrelated `publish`
   method -> no link.

4. **aio-pika RabbitMQ producer and queue consumer.**
   Frequency `0 / 0`; current support: none. First bounded task: add
   `support/python/messaging/aio-pika/` (`about.yaml`, `queues.yaml`, `example/`)
   for `aio_pika`. Cover `default_exchange.publish(Message(...), routing_key="orders")`
   as send using `kw:routing_key` or `arg1`, and queue consumers from
   `channel.declare_queue("orders")` or `Queue("orders")` followed by
   `queue.consume(cb)` as receive using the declared queue name; a non-default
   exchange or dynamic queue name stays open. Proof sketch: fixture declares
   `orders`, binds `cb`, and publishes to `default_exchange` with
   `routing_key="orders"` -> send and receive links on `orders`. A named
   exchange, `routing_key` variable, untyped queue parameter and own `consume`
   method -> no link.

5. **kombu RabbitMQ producer and consumer.**
   Frequency `0 / 0`; current support: none. First bounded task: add
   `support/python/messaging/kombu/` (`about.yaml`, `queues.yaml`, `example/`)
   for `kombu`. Map `Producer.publish(..., routing_key="orders")` to send using
   `kw:routing_key` or the matching literal argument, and
   `Consumer(queues=[Queue("orders")], callbacks=[cb])` to receive using literal
   `Queue` names and callback handlers. Proof sketch: fixture publishes and
   consumes `orders` through the default exchange -> send and receive links on
   `orders`; named exchange, dynamic routing key, unknown queue object and own
   `publish` method -> no link.

6. **Kafka consumer constructor and partition-assignment forms.**
   Frequency `0 / 0`; current support: only `send` and `subscribe` methods.
   First bounded task: in `support/python/messaging/kafka/queues.yaml` add a
   `new` entry for `KafkaConsumer` receiving from literal constructor topics,
   and add `assign` for kafka-python and confluent-kafka using literal
   `TopicPartition("orders", ...)` topic fields; keep `subscribe` unchanged.
   Proof sketch: add `KafkaConsumer("orders", ...)` and
   `consumer.assign([TopicPartition("orders", 0)])` to the support example ->
   both give `RECEIVES_FROM orders`; dynamic topic, variable partition list,
   project `assign` method and plain `subscribe` unchanged -> only the existing
   link.

7. **RabbitMQ pika default-exchange guard.**
   Frequency `0 / 0`; current support: `support/python/messaging/pika/`
   currently links any `basic_publish` routing key even when the exchange is
   non-empty. First bounded task: guard `basic_publish` so `routing_key` is a
   queue name only when `exchange` is omitted or literal `""`; non-empty or
   dynamic exchange gives no link. If the queue table cannot express the guard,
   add one shared condition word there for pika and amqplib rather than a
   one-language special case. Proof sketch: add default-exchange publish and
   `exchange="shop", routing_key="routed"` to a pika example; before both link,
   after only the default-exchange publish links `orders`, and a variable
   exchange gives no link. Untyped channel parameter remains unresolved.

8. **Kafka auth settings for existing and added clients.**
   Frequency `0 / 0`; current support: none; config dicts and kwargs are
   ignored. First bounded task: add `example/` fixtures to
   `support/python/messaging/confluent-kafka/`, `kafka/` and `aiokafka/`, and
   emit a bounded auth fact from literal constructor configs: protocol and SASL
   mechanism when both are literal, plus credential presence when a username,
   password or key is set. Never store username, password, token, key or
   host values. Proof sketch: add literal `{"security.protocol": "SASL_SSL",
   "sasl.mechanism": "PLAIN", "sasl.username": "u", "sasl.password": "p"}`
   and the kafka-python kwarg equivalent -> each client call carries
   `auth=SASL_SSL/PLAIN` and `credentials=present`, with neither `u` nor `p` in
   the graph; env/var config and plaintext -> no guessed auth fact.

9. **RabbitMQ auth settings for pika, aio-pika and kombu.**
   Frequency `0 / 0`; current support: none. First bounded task: in the three
   RabbitMQ client examples, emit only auth/credential presence from literal
   forms: pika `PlainCredentials` passed to `ConnectionParameters` and
   `URLParameters("amqp://...")`, aio-pika `connect_robust` literal URL or
   `login`/`password`, kombu literal AMQP broker URL or connection credentials.
   Never store credentials, host or vhost text. Proof sketch: each client gets
   one literal credentialed connection -> `auth=plain` or `auth=url` plus
   `credentials=present`; no secret or host appears in the graph; credentials
   from environment variables, defaults or dynamic calls -> no auth fact.

10. **NATS auth settings.**
    Frequency `0 / 0`; current support: none. First bounded task: after gap 1,
    extend the NATS example and table for literal auth presence from
    `nats.connect("nats://...")`, `user`/`password`, `token`, `nkeys_seed`,
    `credentials`, and `tls`; record only the auth kind and credential presence,
    never secrets, credential file paths or hosts. Proof sketch: add one URL,
    one token and one credentials option to the NATS example -> auth facts
    `url`, `token` and `credentials` with `credentials=present`, without secret
    or path text; plain `nats://host` with no credentials, env-driven values
    and variable options -> no auth fact.
