# Depth check: Spring Kafka, RabbitMQ and JMS

Checked 2026-12-31. Public projects available for this check (read only):
`spring-petclinic` (Spring Boot MVC and Data JPA) and `quarkus-quickstarts` (its
Spring compatibility modules use Spring MVC/Data annotations on Quarkus). Neither
depends on Spring Kafka, Spring AMQP/RabbitMQ or Spring JMS, and neither contains a
`@KafkaListener`, `@RabbitListener`, `@JmsListener` or a Spring messaging template.
Their observed frequency for every form below is therefore 0: that means "not sampled",
not "rare". The counts in the fixture frequency column come from this repository's
checked-in support examples and Java examples (test inputs copied from real forms, not
evidence of real-world use). A public project using these APIs must be indexed before
an implementation task is opened; the proof sketches below are the acceptance checks
to run on that project.

## Commands (every number)

```sh
. tools/env.sh
P=~/Developer/grafel-work/corpora/spring-petclinic
Q=~/Developer/grafel-work/corpora/quarkus-quickstarts
git -C "$P" grep -lE '@(KafkaListener|RabbitListener|JmsListener)\b|\b(KafkaTemplate|RabbitTemplate|JmsTemplate|JmsMessagingTemplate|RabbitMessagingTemplate|SimpMessagingTemplate)\b' -- '*.java' '*.xml' '*.properties' '*.yml' '*.yaml' | wc -l   # 0
git -C "$Q" grep -lE '@(KafkaListener|RabbitListener|JmsListener)\b|\b(KafkaTemplate|RabbitTemplate|JmsTemplate|JmsMessagingTemplate|RabbitMessagingTemplate|SimpMessagingTemplate)\b' -- '*.java' '*.xml' '*.properties' '*.yml' '*.yaml' | wc -l   # 0

grep -rl 'import org.springframework.kafka.annotation.KafkaListener' support/jvm/spring/kafka/example examples --include='*.java' | wc -l   # 5 files, one literal @KafkaListener topic each
grep -rn -E '@KafkaListener\b' support/jvm/spring/kafka/example examples --include='*.java' | grep -v '/expected/' | grep -vE ':[0-9]+:[[:space:]]*(/\*|//|\*)' | wc -l   # 6: 5 Spring + 1 lookalike local annotation
grep -rn -E '@RabbitListener\b' support/jvm/spring/amqp/example examples --include='*.java' | grep -v '/expected/' | grep -vE ':[0-9]+:[[:space:]]*(/\*|//|\*)' | wc -l   # 3: 1 Spring literal, 1 Spring dynamic, 1 lookalike
grep -rn -E '@JmsListener\b|\b(JmsTemplate|JmsMessagingTemplate)\b' support examples --include='*.java' | grep -v '/expected/' | wc -l   # 0
grep -rn -E 'kafkaTemplate\.send\(|kafka\.send\(' support/jvm/spring/kafka/example examples --include='*.java' | grep -v '/expected/' | wc -l   # 4: 2 Spring literal, 1 Spring dynamic, 1 lookalike local KafkaTemplate
grep -rn -E 'rabbitTemplate\.convertAndSend\(' support/jvm/spring/amqp/example examples --include='*.java' | grep -v '/expected/' | wc -l   # 3: 1 Spring literal, 1 Spring dynamic, 1 lookalike local RabbitTemplate
grep -rnE 'rabbitTemplate\.(send|convertSendAndReceive|receive|receiveAndConvert)\(' support/jvm/spring/amqp/example --include='*.java' | wc -l   # 0
grep -rnE 'kafkaTemplate\.(sendDefault|convertAndSend)\(|kafkaTemplate\.send\(new ProducerRecord' support/jvm/spring/kafka/example --include='*.java' | wc -l   # 0

python3 tools/examples.py jvm/spring/kafka   # 1 examples: 1 as expected, 0 differ, 0 failed, 0 open, 0 written
python3 tools/examples.py jvm/spring/amqp    # 1 examples: 1 as expected, 0 differ, 0 failed, 0 open, 0 written
find support/jvm/spring -maxdepth 1 -type d | sort   # no jms directory
```

Counted by reading, without a command: the current support rules and the fixture graphs.
The Spring rules cover only `@KafkaListener(topics | value)` / `@RabbitListener(queues | value)`
with constant strings and `KafkaTemplate.send` / `RabbitTemplate.convertAndSend` with a
constant first string argument (`support/jvm/spring/kafka/rules.yaml`,
`support/jvm/spring/amqp/rules.yaml`). The send rules' `take: string` and listener `args` read constant strings
(including a constant list such as `topics = {"a", "b"}`, which makes one topic per
element) and does not reject property placeholders such as `"${orders.topic}"`; the
latter is therefore a wrong-link risk, verified against a scratch index of a small form
without changing the repository.

## Counts

### Public projects (real-repository sample)

| Project | Listener annotations (`KafkaListener`, `RabbitListener`, `JmsListener`) | Messaging template types (`KafkaTemplate`, `RabbitTemplate`, `JmsTemplate`, `JmsMessagingTemplate`, `RabbitMessagingTemplate`, `SimpMessagingTemplate`) |
|---|---:|---:|
| `spring-petclinic` | 0 | 0 |
| `quarkus-quickstarts` | 0 | 0 |

`quarkus-quickstarts` has three files naming `KafkaAdminClient` from the Apache Kafka
admin API (`kafka-bare-quickstart`), not Spring Kafka; it is outside this check.

### Kafka (`support/jvm/spring/kafka/`)

| Form | Public projects | Fixture frequency | Found | Missing | Wrong | Current support folder / coverage |
|---|---:|---:|---:|---:|---:|---|
| `@KafkaListener(topics = "literal")` / `value = "literal"` | 0 | 5 | 5 | 0 | 0 | `support/jvm/spring/kafka/` (`spring-kafka-listener`, `from: org.springframework.kafka.annotation`); literal alias included |
| `@KafkaListener` with a dynamic topic value | 0 | 0 | 0 | 0 | 0 | same rule reads constants only; no link is correct |
| `@KafkaListener(topics = {"a", "b"})` constant list | 0 | 0 | 0 | 0 | 0 | engine `consts` reads constant lists and emits one topic per element; not in the support example |
| `@KafkaListener(topics = "${...}")` placeholder | 0 | 0 | 0 | 0 | not guarded | same rule accepts any literal string; scratch probe linked a `${orders.topic}` node |
| `@KafkaListeners` repeatable container | 0 | 0 | 0 | 0 | 0 | already covered: the rule reads nested `@KafkaListener` annotations inside the container (scratch probe linked `a.t` and `b.t`); not in the support example |
| class-level `@KafkaListener` with `@KafkaHandler`, `topicPartitions = @TopicPartition(...)` | 0 | 0 | 0 | not covered | 0 | no rule for these forms |
| `KafkaTemplate.send("literal", ...)` | 0 | 2 | 2 | 0 | 0 | `support/jvm/spring/kafka/` (`spring-kafka-send`, first string argument of `send`) |
| `KafkaTemplate.send(dynamic, ...)` | 0 | 1 | 0 | 0 | 0 | dynamic first argument gives no link, as documented |
| `KafkaTemplate.send(ProducerRecord)` / `send(Message)` / `sendDefault(...)` | 0 | 0 | 0 | not covered | 0 | only `send` with a literal first string is covered; `sendDefault` needs a default-topic setting |
| Lookalike: local `@KafkaListener` annotation and local `KafkaTemplate` class/send | 0 | 1 annotation + 1 lookup call | 0 | 0 | 0 | support example's lookalike package correctly does not link |

### RabbitMQ / Spring AMQP (`support/jvm/spring/amqp/`)

| Form | Public projects | Fixture frequency | Found | Missing | Wrong | Current support folder / coverage |
|---|---:|---:|---:|---:|---:|---|
| `@RabbitListener(queues = "literal")` / `value = "literal"` | 0 | 1 | 1 | 0 | 0 | `support/jvm/spring/amqp/` (`spring-amqp-listener`, `from: org.springframework.amqp.rabbit.annotation`) |
| `@RabbitListener` with a dynamic queue value | 0 | 1 | 0 | 0 | 0 | same rule reads constants only; no link is correct |
| `@RabbitListener(queues = {"a", "b"})` constant list | 0 | 0 | 0 | 0 | 0 | engine constant-list path; not in the support example |
| `@RabbitListener(queues = "${...}")` placeholder | 0 | 0 | 0 | 0 | not guarded | same rule accepts any literal string; scratch probe linked a placeholder |
| `@RabbitListeners` repeatable container | 0 | 0 | 0 | 0 | 0 | already covered: the rule reads nested `@RabbitListener` annotations inside the container (scratch probe linked both queues); not in the support example |
| `queuesToDeclare = @Queue("...")`, `bindings = @QueueBinding(...)` | 0 | 0 | 0 | not covered | 0 | no rule for nested `@Queue`/`@QueueBinding` arguments |
| `RabbitTemplate.convertAndSend("exchange", "routing.key", body)` | 0 | 1 | 1 | 0 | 0 | `support/jvm/spring/amqp/` (`spring-amqp-send`, first string argument of `convertAndSend`) |
| `RabbitTemplate.convertAndSend(dynamic, "routing.key", body)` | 0 | 1 | 0 | 0 | 0 | dynamic first argument gives no link |
| `RabbitTemplate.send`, `convertSendAndReceive`, `receive`, `receiveAndConvert`, `RabbitMessagingTemplate` | 0 | 0 | 0 | not covered | 0 | only `convertAndSend` is in the rule; receive/send methods and the wrapper template have no rule |
| Lookalike: local `@RabbitListener` annotation and local `RabbitTemplate`/`convertAndSend` | 0 | 1 annotation + 2 calls | 0 | 0 | 0 | support example's lookalike package correctly does not link |

### JMS (`support/jvm/spring/jms/` does not exist)

| Form | Public projects | Fixture frequency | Found | Missing | Wrong | Current support folder / coverage |
|---|---:|---:|---:|---:|---:|---|
| `@JmsListener(destination = "literal")` | 0 | 0 | 0 | not covered | 0 | new folder `support/jvm/spring/jms/` needed (`org.springframework.jms.annotation`) |
| `@JmsListener` dynamic/placeholder destination, `@JmsListeners` repeatable | 0 | 0 | 0 | not covered | 0 | no rule or example |
| `JmsTemplate.convertAndSend("queue", body)` / `send("queue", MessageCreator)` | 0 | 0 | 0 | not covered | 0 | new folder jms (`org.springframework.jms.core`) |
| `JmsTemplate.receive("queue")` / `receiveAndConvert("queue")` | 0 | 0 | 0 | not covered | 0 | no rule; caller is a subscriber |
| `JmsMessagingTemplate.convertAndSend("queue", body)` | 0 | 0 | 0 | not covered | 0 | wrapper type in `org.springframework.jms.core`; no rule |
| `@EnableJms`, `@EnableKafka`, `@EnableRabbit` configuration annotations | 0 | 0 | 0 | not topic operations | 0 | no link expected; they enable containers, they do not name a topic |

### What is covered now

- Kafka listener literals and `KafkaTemplate.send` literals: `support/jvm/spring/kafka/`
  (`about.yaml`, `rules.yaml`, `example/`), rules `spring-kafka-listener`,
  `spring-kafka-send`.
- AMQP listener literals and `RabbitTemplate.convertAndSend` literals:
  `support/jvm/spring/amqp/` (`about.yaml`, `rules.yaml`, `example/`), rules
  `spring-amqp-listener`, `spring-amqp-send`.
- Lookalike guards, dynamic values and comments are already tested in both support
  examples; both support examples pass their checked expected graphs.
- JMS has no support folder, no rule and no example. The two Spring folders share no
  JMS or generic messaging template word; `docs/formats.md` "Spring messaging" names
  only `support/jvm/spring/kafka/` and `support/jvm/spring/amqp/`.

## Ranked gaps

Ranking rule: wrong-link risk first, then complete missing framework coverage with a
clear bounded rule, then breadth inside existing folders. Every real-repository
frequency is 0 in the available sample, so none of these may be implemented from this
check alone; each proof sketch is the acceptance test to run on a real project first.

| Rank | Missing form | Frequency observed | Current support folder | First bounded task candidate | Proof sketch |
|---:|---|---:|---|---|---|
| 1 | Property placeholders (`${...}`, `#{...}`) in listener topics/queues and template destinations are accepted as literal topic names | 0 public, 0 fixtures; scratch probe linked `${orders.topic}` | `support/jvm/spring/kafka/`, `support/jvm/spring/amqp/` (send rules use `take: string`, listener rules use `args`); rule engine `src/core/rules.blood`, `src/link/rules/rules_notes.blood` | Add a placeholder guard to constant string reads for message topics (for example an optional rule var flag that drops strings containing `${` or `#{`), set it in the two Spring rules' `take: string` and `args` reads, and add placeholder lines to both support examples | Add `@KafkaListener(topics = "${orders.topic}")`, `kafkaTemplate.send("${orders.topic}", ...)`, `@RabbitListener(queues = "${orders.queue}")`, `rabbitTemplate.convertAndSend("${orders.exchange}", ...)` to the examples. Expected graph adds no topic node or link for any of them; existing literal and final-constant links stay. Edges: `#{...}` SpEL, values with literal text around `${...}`, constant `final String` containing a placeholder; run `python3 tools/examples.py jvm/spring` and the two public projects unchanged |
| 2 | Spring JMS listener: `@JmsListener(destination = "literal")` | 0 public, 0 fixtures | none; new `support/jvm/spring/jms/` (`about.yaml`, `rules.yaml`, `example/`) | Add `about.yaml` with `org.springframework.jms.annotation`/`org.springframework.jms.core` and a listener rule reading `destination` from an imported `JmsListener`, emitting a shared `SCOPE.MessageTopic` and `SUBSCRIBES_TO` | New support example with `@JmsListener(destination = "orders") void onOrder(...)`, a lookalike local `@JmsListener` in another package and a dynamic `destination = queueName`. Expected graph has `topic orders` and `onOrder -SUBSCRIBES_TO-> orders`; dynamic and lookalike give no topic/link; run `python3 tools/examples.py jvm/spring/jms`. Edges: placeholder destination (depends on rank 1), missing/empty destination, non-imported annotation; `@JmsListeners` is follow-up rank 6 |
| 3 | Spring JMS templates: `JmsTemplate.convertAndSend/send` and `JmsMessagingTemplate.convertAndSend` (plus `JmsTemplate.receive/receiveAndConvert`) | 0 public, 0 fixtures | none; `support/jvm/spring/jms/` | Add `spring-jms-send` (`org.springframework.jms.core.JmsTemplate`, methods `convertAndSend`, `send`, first literal String destination -> `PUBLISHES_TO`) and `spring-jms-receive` (`receive`, `receiveAndConvert`, first literal String destination -> `SUBSCRIBES_TO`), then `JmsMessagingTemplate.convertAndSend` in the same folder; extend the JMS example | Example `JmsPublisher.publish` calls `jmsTemplate.convertAndSend("orders", body)` and `jmsMessagingTemplate.convertAndSend("orders", body)`, `JmsReceiver.poll` calls `jmsTemplate.receive("orders")`. Expected graph: publisher `PUBLISHES_TO` `orders`, poller `SUBSCRIBES_TO` `orders`; unknown/dynamic destination, `new Queue(dynamic)` and lookalike local `JmsTemplate` give no link; `python3 tools/examples.py jvm/spring/jms` |
| 4 | Spring AMQP listener declarations: `queuesToDeclare = @Queue(...)`, `bindings = @QueueBinding(...)` | 0 public, 0 fixtures | `support/jvm/spring/amqp/` | Read a literal queue name from a nested `@Queue` (`value` or `name`) inside `queuesToDeclare`/`bindings`, emit one shared topic per queue and `SUBSCRIBES_TO`; keep `queues`/`value` rules; add nested-argument support only if the rules engine cannot read it today | Extend the AMQP example with `@RabbitListener(queuesToDeclare = @Queue("orders.created"))` and `@RabbitListener(bindings = @QueueBinding(value = @Queue(name = "payments"), exchange = @Exchange("orders.exchange"), key = "payments")))`. Expected graph: `SUBSCRIBES_TO` `orders.created` and `payments`; anonymous/dynamic `@Queue` and lookalike local annotation give none; `RabbitPublisher` links unchanged; `python3 tools/examples.py jvm/spring/amqp` |
| 5 | Spring AMQP template breadth: `RabbitTemplate.send`, `convertSendAndReceive`, `receive`, `receiveAndConvert` and `RabbitMessagingTemplate.convertAndSend` | 0 public, 0 fixtures | `support/jvm/spring/amqp/` | Add methods to the existing literal-first-argument rule with `PUBLISHES_TO` (`send`, `convertSendAndReceive`) and a `SUBSCRIBES_TO` rule for `receive`/`receiveAndConvert`; add `RabbitMessagingTemplate.convertAndSend` as a wrapper publishing its literal routing key/destination. Start with the three template methods, wrapper in the same task only if its package/import test fits | Extend `RabbitPublisher` with `rabbitTemplate.send("exchange", "routing.key", message)` and `rabbitTemplate.convertSendAndReceive("exchange", "routing.key", body)`; add a receiver method `rabbitTemplate.receiveAndConvert("orders")` and `rabbitMessagingTemplate.convertAndSend("orders", body)`. Expected graph has `PUBLISHES_TO`/`SUBSCRIBES_TO` `orders` appropriately; dynamic first arg, two-argument `convertAndSend(routingKey, body)` (first arg still linked), and lookalike local classes give no wrong links; run the AMQP example |
| 6 | Repeatable listener containers: `@JmsListeners` (Kafka and Rabbit repeatable containers already link nested annotations) | 0 public, 0 fixtures | `support/jvm/spring/jms/` (new), `support/jvm/spring/amqp/`, `support/jvm/spring/kafka/` | No engine change: the engine already reads nested `@RabbitListener` and `@KafkaListener` annotations inside repeatable containers (scratch probe linked both queues/topics). Add `@JmsListeners` coverage automatically with the rank 2 `@JmsListener` rule, and add repeatable lines to the three support examples | Example contains `@KafkaListeners({@KafkaListener(topics = "a"), @KafkaListener(topics = "b")})`, `@RabbitListeners({@RabbitListener(queues = "q")})` and `@JmsListeners({@JmsListener(destination = "j")})`. Expected graph has one shared topic and `SUBSCRIBES_TO` link per nested listener (`a`, `b`, `q`, `j`); an empty container and dynamic nested values give none; existing single annotations unchanged; `python3 tools/examples.py jvm/spring` |
| 7 | Spring Kafka listener breadth: class-level `@KafkaListener` with `@KafkaHandler` methods and `topicPartitions = @TopicPartition(topic = "...")` | 0 public, 0 fixtures | `support/jvm/spring/kafka/` | Add a class rule/annotation path for class-level `@KafkaListener(topics = "literal")` and map its `@KafkaHandler` methods to the topic; separately read literal `topicPartitions` topic names (`@TopicPartition(topic = "orders")`). First bounded task: `topicPartitions` only; class-level handler is the next | Extend the Kafka example with `@KafkaListener(topicPartitions = @TopicPartition(topic = "orders.parts", partitions = {"0", "1"}))` and a class-level `@KafkaListener(topics = "grouped")` class with `@KafkaHandler void on(...)`. Expected graph: `SUBSCRIBES_TO` `orders.parts` from the method and `SUBSCRIBES_TO` `grouped` from each `@KafkaHandler`; non-`@KafkaHandler` methods, dynamic topic, and lookalike local annotations give none; run the Kafka example |
| 8 | Spring Kafka template breadth: `KafkaTemplate.send(ProducerRecord)` with a literal record topic, and `sendDefault` with a default-topic setting | 0 public, 0 fixtures | `support/jvm/spring/kafka/` | Read a literal topic from `new ProducerRecord<>("orders", ...)` passed as the first argument of `send` and emit `PUBLISHES_TO`; leave `sendDefault` unlinked unless a literal `spring.kafka.template.default-topic` is present in the project's Spring settings (do not guess a default) | Extend `OrderPublisher` with `kafkaTemplate.send(new ProducerRecord<>("orders.records", "id", body))` and `kafkaTemplate.sendDefault(body)`. Expected graph adds `PUBLISHES_TO` `orders.records`; `sendDefault` without a settings key gives no topic, and with `spring.kafka.template.default-topic=orders.default` gives `PUBLISHES_TO` `orders.default`; a record built from a variable gives none; run the Kafka example |
| 9 | Other Spring messaging destination templates: generic `MessagingTemplate` / `RabbitMessagingTemplate` destinations not covered by the three clients | 0 public, 0 fixtures | `support/jvm/spring/amqp/` (Rabbit wrapper); new `support/jvm/spring/messaging/` if generic `org.springframework.messaging.core` is needed | Wait for a real project showing the wrapper; then add a narrow literal-destination rule in the folder that owns the import (`RabbitMessagingTemplate` in amqp, `JmsMessagingTemplate` in jms, generic `MessagingTemplate` in a new folder). No implementation now | No implementation until a public project uses it. When one does, add its literal destination call to the matching example, assert one shared topic and `PUBLISHES_TO`/`SUBSCRIBES_TO`, dynamic/placeholder destinations none, local lookalike classes none, and rerun that example plus the public project |

### What is missing from this check

- No local public project uses Spring Kafka, Spring AMQP or Spring JMS. Every
  real-repository count is 0, so ranks 1-9 are unmeasured on real use; index a public
  Spring messaging project and repeat the commands before opening implementation tasks.
- `@EnableKafka`, `@EnableRabbit`, `@EnableJms`, `KafkaAdmin`/`RabbitAdmin`/`AmqpAdmin`,
  `NewTopic`, `Queue` and `Exchange` declarations were not counted as topic links: they
  configure containers or brokers rather than name a producer/consumer operation. They
  appeared 0 times in the available public projects and fixtures.
- The Kafka and AMQP support examples test literal and dynamic values plus lookalikes;
  they do not yet test placeholders, constant lists, repeated annotations or nested
  listener bindings. Ranks 1, 4 and 6 add those cases to the examples first.
- `examples/together/topic-join-across-repos/expected/open.txt` appears stale: a fresh
  index of that folder links both `Billing.on -SUBSCRIBES_TO-> orders.created` and
  `OrderProducer.send -PUBLISHES_TO-> orders.created` to one shared topic node, while
  the open note says the publisher is not linked. That is outside this check and was
  noted separately.
