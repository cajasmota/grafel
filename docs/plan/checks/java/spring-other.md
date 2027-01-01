# Check on real projects: Spring events, integration, cloud, batch and scheduling

Checked 2026-12-31. Repositories read:

- `spring-petclinic` (public), at its current local checkout.
- `quarkus-quickstarts` (public), at its current local checkout.
- One private multi-module Spring repository, counted only in aggregate; no repository name, module name or path is written here.

"True" is read from source (`git grep`, `grep` and reading), never from grafel. Frequency is main source only unless a test count is named. A form is "covered" only when a `support/` folder or named rules file emits it today; "missing" means the source form gives no link or node. Found counts for public repositories come from `./grafel index`; the private repository has no local index in this check, so its current coverage is judged from the rule tables and a scratch fixture containing equivalent public-name forms.

## Commands (every number)

```sh
. tools/env.sh
T=/private/var/folders/6f/1pcqcm250bg1zc4w6yx1x5fm0000gn/T/opencode/t1172
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/quarkus-quickstarts $T/quarkus
GRAFEL_METRICS=0 ./grafel index ~/Developer/grafel-work/corpora/spring-petclinic $T/petclinic
Q=~/Developer/grafel-work/corpora/quarkus-quickstarts
P=~/Developer/grafel-work/corpora/spring-petclinic
# R is the private repository root; its value is not recorded here.
git -C $P grep -nE '@(EventListener|TransactionalEventListener)|ApplicationListener|publishEvent|@Scheduled|@Async|@FeignClient|org\.springframework\.(integration|batch|cloud)' -- '*.java' | wc -l  # 1 (test ApplicationListener only)
git -C $Q grep -nE '@Scheduled' -- '*.java' | wc -l  # 8: 4 Spring, 4 Quarkus
git -C $Q grep -nE 'org\.springframework\.(context\.event|integration|cloud|batch)|@FeignClient' -- '*.java' | wc -l  # 0
sqlite3 $T/quarkus/graph.db "select count(*) from link where kind=18;"  # 8 schedules with TRIGGERS: 4 Spring, 4 Quarkus
grep -rnE '^\s*@EventListener' $R --include='*.java' | grep -v '/test/' | wc -l  # 7
grep -rnE '^\s*@TransactionalEventListener' $R --include='*.java' | grep -v '/test/' | wc -l  # 3
grep -rnE '^\s*@Scheduled' $R --include='*.java' | grep -v '/test/' | wc -l  # 12
grep -rnE '^\s*@Async' $R --include='*.java' | grep -v '/test/' | wc -l  # 15
grep -rnE 'implements .*ApplicationListener<' $R --include='*.java' | grep -v '/test/' | wc -l  # 15
grep -rnE 'extends ApplicationEvent\b' $R --include='*.java' | grep -v '/test/' | wc -l  # 16
grep -rnE 'implements .*ApplicationEventPublisherAware' $R --include='*.java' | grep -v '/test/' | wc -l  # 3
grep -rnE '\.publishEvent\(' $R --include='*.java' | grep -v '/test/' | grep -vE ':[0-9]+:[[:space:]]*(//|\*)' | wc -l  # 40; 36 Spring, 4 non-Spring
grep -rnE '^\s*@SqsListener' $R --include='*.java' | grep -v '/test/' | wc -l  # 21
grep -rnE 'org\.springframework\.batch' $R --include='*.java' | grep -v '/test/' | wc -l  # 11 import sites in 7 main files
grep -rnE 'org\.springframework\.integration' $R --include='*.java' | wc -l  # 0
grep -rnE '@FeignClient|org\.springframework\.cloud\.gateway|RouteLocator' $R --include='*.java' | wc -l  # 0
grep -rlE 'spring-cloud-(dependencies|aws|starter)|io\.awspring\.cloud' $R --include='pom.xml' | wc -l  # 18 modules
```

Counted by reading, without a command: the 25 direct `new Event(...)` and 11 variable `publishEvent` calls; the 6-way breakdown of the 7 main `@EventListener` sites; the 11-way breakdown of the 12 main `@Scheduled` sites; the 1 job, 1 step and 3 batch components; the 19 SpEL and 2 property-placeholder `@SqsListener` values. The private source was not available for this re-check, so the two private sites left unclassified below are recorded as unclassified rather than assigned a form.

## Counts

### Spring events

| Form | Frequency (main) | Current support / coverage | First bounded task candidate |
|---|---:|---|---|
| `@EventListener` on method, event type from parameter | 5 private methods | covered: `support/jvm/spring/events` (`spring-event-listener`) | none; covered |
| `@EventListener(EventClass.class)` with no typed parameter | 1 private method | covered by `spring-event-listener`; scratch fixture gives the topic | none; covered |
| Unclassified main `@EventListener` site (one of the 7 grep hits) | 1 private method | not classified in this check; private source not available for the re-check | none |
| `@TransactionalEventListener(phase = AFTER_COMMIT, fallbackExecution = true)` | 3 private methods | covered: `support/jvm/spring/events` (extra phase/fallback args ignored) | none; covered |
| `ApplicationEventPublisher.publishEvent(new Event(...))` | 25 private calls | covered: `support/jvm/spring/events` (`spring-publish`) | none; covered |
| `ApplicationEventPublisher.publishEvent(variable)` | 11 private calls | covered when the variable's declared type is the event (scratch fixture confirmed) | none; covered |
| `ApplicationContext.publishEvent(...)` | 0 private, 0 public | covered: `support/jvm/spring/events` (`spring-publish`) | none; covered |
| `implements ApplicationEventPublisherAware` with setter and field | 3 private classes | call rule resolves the field type `ApplicationEventPublisher`; publishes covered (scratch fixture confirmed) | none; covered |
| `implements ApplicationListener<Event>` | 15 private classes (14 project events + `ContextRefreshedEvent`) | **missing**: `support/jvm/spring/events` only reads annotations; no topic or `SUBSCRIBES_TO` | gap 1 |
| `extends ApplicationEvent` event classes | 16 private classes | no dedicated rule; event class names are still used by publisher/listener rules | none; not itself a missing link |
| Test-only `@EventListener` / `ApplicationListener` | 2 private test methods; 1 public test listener | not counted as main use | none |

Total Spring publisher calls: 36 (25 object creations, 11 variables) in 24 classes injecting `ApplicationEventPublisher`; the other 4 `publishEvent` calls are non-Spring clients (`daprClient`, project `eventClient`) and are not counted. Public `spring-petclinic` and `quarkus-quickstarts` have no main Spring event form.

### Spring Integration flows

| Form | Frequency (main) | Current support / coverage | First bounded task candidate |
|---|---:|---|---|
| `org.springframework.integration` annotations, gateways, channels, `IntegrationFlow` DSL | 0 private, 0 public (main and test) | **missing**: no `support/jvm/spring/integration/` | gap 6 |

The private repository has integration-named services, but they use external channel XML, not `org.springframework.integration`; they are not counted here.

### OpenFeign, Gateway and Cloud

| Form | Frequency (main) | Current support / coverage | First bounded task candidate |
|---|---:|---|---|
| `@FeignClient(name, path)` interface plus `@GetMapping`/`@PostMapping` methods | 0 private, 0 public | covered: `support/jvm/spring/openfeign`; path join and `REQUESTS` endpoint shown by its example | none observed; see open note |
| `@EnableFeignClients` | 0 private, 0 public | no rule needed for endpoint links; not observed | none observed |
| Spring Cloud Gateway route (`org.springframework.cloud.gateway`, `RouteLocator`, `spring.cloud.gateway.routes`) | 0 private, 0 public | **missing**: no `support/jvm/spring/gateway/` | gap 7 |
| Spring Cloud AWS `@SqsListener` | 21 private handlers: 19 SpEL `#{...}`, 2 `${...}` placeholders | **partial/missing**: no `support/jvm/spring/cloud/`; generic `rules/calls/aws.json` lists `SqsListener` as an SQS receive listener and already emits a shared topic (`sqs:${QUEUE_NAME}` for `${...}`) and `RECEIVES_FROM` for literal and placeholder values; SpEL `#{...}` gives none | gap 2 |
| `spring-cloud-*` dependencies only (BOM, starter) | 18 private modules | not a linking form by itself | none |
| Spring Cloud Config/Bus/Stream/Hystrix code | 0 private, 0 public | no support folder; not observed | none observed |

The private repository's gateway-named classes are header-propagation and security filters, not Spring Cloud Gateway routes; they are not counted as Gateway routes. S3 and SQS client calls in the private repository use the plain AWS SDK (`software.amazon.awssdk`), not Spring Cloud templates; only `@SqsListener` is counted as a Spring Cloud AWS form.

### Spring Batch

| Form | Frequency (main) | Current support / coverage | First bounded task candidate |
|---|---:|---|---|
| `new JobBuilder("...", jobRepository).start(step).build()` in `@Bean Job` | 1 private job | **missing**: no `support/jvm/spring/batch/` | gap 3 |
| `new StepBuilder("...", jobRepository).chunk(...).reader(...).processor(...).writer(...)` in `@Bean Step` | 1 private step | **missing** | gap 3 |
| `FlatFileItemReader` subclass with `@StepScope` | 1 private reader | **missing** | gap 3 |
| `ItemProcessor<In, Out>` implementation with `@StepScope` | 1 private processor | **missing** | gap 3 |
| `ItemWriter<T>` implementation | 1 private writer | **missing** | gap 3 |
| `TaskExecutorJobLauncher` bean and `jobLauncher.run(job, JobParameters)` | 1 bean, 1 launch site | **missing** | gap 3 |
| `@EnableBatchProcessing`, `JobBuilderFactory`, `StepBuilderFactory` | 0 private (Batch 5 code; only comments mention older forms) | not needed for observed code | none |
| Batch integration test using `JobLauncher` | 1 private test class | test only; not counted in main | none |

Public `spring-petclinic` and `quarkus-quickstarts` have no Spring Batch code. The private repository has one job and one chunk-oriented step; all batch topology links are absent from the graph.

### Spring scheduling

| Form | Frequency (main) | Current support / coverage | First bounded task candidate |
|---|---:|---|---|
| `@Scheduled(cron = "...")` literal | 1 private; 1 public Spring (`spring-scheduled-quickstart`) | covered: `support/jvm/spring/scheduling`; public 4 Spring schedules all found with `TRIGGERS` | none; covered |
| `@Scheduled(cron = "${...}")` placeholder | 4 private; 1 public Spring | covered; schedule keeps the placeholder as written | none; covered |
| `@Scheduled(fixedRate = 1000)` and `fixedRateString = "${...}"` | 2 public Spring; 1 private `fixedRateString` | covered | none; covered |
| `@Scheduled(fixedRate = CONSTANT)` where constant is `static final long` | 1 private | **missing**: rule emits no schedule when the argument is an identifier (scratch fixture confirmed) | gap 4 |
| `@Scheduled(fixedDelay = 5000/30000L)` | 3 private | covered | none; covered |
| `@Scheduled(fixedDelayString = "${...}", initialDelay = 60000)` | 1 private | partial: delay schedule is emitted; `initialDelay` is ignored | noted, not ranked |
| Unclassified main `@Scheduled` site (one of the 12 grep hits) | 1 private | not classified in this check; private source not available for the re-check | none |
| `@Async` / `@Async("bean")` | 15 private methods | covered: `support/jvm/spring/scheduling` emits `runs = beside` | none; covered |
| `@EnableScheduling` / `@EnableAsync` | 8 / 5 private classes | configuration markers; no link or fact emitted, and no missing link counted | none |
| Quarkus `@Scheduled(cron = ...)` picked up by Spring rule | 2 public schedules in `scheduler-quickstart` | wrong provenance: Spring scheduling rules have no `from` import gate, so these two carry `spring-scheduled-cron`; names and `TRIGGERS` are correct | gap 5 |
| Quarkus `@Scheduled(every = ...)` | 2 public schedules: `quartz-quickstart` and `scheduler-quickstart` | covered: `support/jvm/quarkus/scheduler` (`quarkus-scheduled-every`); both found with `TRIGGERS` | none; covered |

Public `quarkus-quickstarts` has 8 source `@Scheduled` sites, 8 schedule nodes and 8 `TRIGGERS` links: 4 in `spring-scheduled-quickstart` (all correctly covered by `spring-scheduled-*` rules), 2 Quarkus `@Scheduled(every = ...)` in `quartz-quickstart` and `scheduler-quickstart` (covered by `quarkus-scheduled-every`), and 2 Quarkus `@Scheduled(cron = ...)` in `scheduler-quickstart` cross-attributed to `spring-scheduled-cron`. `spring-petclinic` has 0 schedules.

## Ranked gaps

1. **Spring events: `ApplicationListener<T>` implementations.** Frequency: 15 main classes (14 project event types and 1 `ContextRefreshedEvent`), all missing a `SUBSCRIBES_TO` link and topic; current `support/jvm/spring/events` covers only annotation listeners and publisher calls. Bounded task: add a method rule keyed by `implements: [org.springframework.context.ApplicationListener]` and `method_name: onApplicationEvent`, read parameter 0's type as the shared topic, and emit `SUBSCRIBES_TO` from the method. Folders: `support/jvm/spring/events/rules.yaml` and its `example/`. Proof sketch: input `class AuditListener implements ApplicationListener<OrderPlaced> { public void onApplicationEvent(OrderPlaced event) {} }` gives `AuditListener.onApplicationEvent -SUBSCRIBES_TO-> OrderPlaced`; lookalike class with `onApplicationEvent(OrderPlaced)` but no interface gives no topic; existing `@EventListener` and `publishEvent` example lines stay unchanged.

2. **Spring Cloud AWS: `@SqsListener` queue names.** Frequency: 21 main handlers (19 SpEL expressions, 2 property placeholders, 0 literals); current no `support/jvm/spring/cloud/` folder, and generic `rules/calls/aws.json` already gives literal and placeholder values a shared topic and `RECEIVES_FROM` (for placeholders `sqs:${QUEUE_NAME}`), while the 19 SpEL handlers have no link. Bounded task: new `support/jvm/spring/cloud/` rules for `io.awspring.cloud.sqs.annotation.SqsListener`; only a literal queue name gives a shared queue/topic node and `SUBSCRIBES_TO` from the method; a `${...}` placeholder or a SpEL `#{...}` expression gives no new link from this rule. Rule tables read only annotation arguments and keep placeholders as written, so property resolution from `application.properties`/YAML is not part of this task. Folders: `support/jvm/spring/cloud/{about.yaml,rules.yaml,example/}`. Proof sketch: input `@SqsListener("orders") void on(Message m) {}` gives topic `orders` and `on -SUBSCRIBES_TO-> orders`; lookalike `@SqsListener("${queue.name}")` and `@SqsListener("#{queueConfiguration.getQueue()}")` give no `SUBSCRIBES_TO` link (the placeholder keeps its existing generic `RECEIVES_FROM` link). This bounded task would link 0 of the 21 observed private handlers; property placeholders would need a separate `src/` extraction task.

3. **Spring Batch: job, step and component topology.** Frequency: 1 job, 1 step, 1 reader, 1 processor, 1 writer, 1 launcher bean, 1 launch site; current no `support/jvm/spring/batch/` and no batch facts or links. Bounded task: new `support/jvm/spring/batch/` rules for literal `JobBuilder("name", ...).start(step)` and `StepBuilder("name", ...).chunk(...).reader(x).processor(y).writer(z)`; emit facts on the `@Bean` methods (`batch-job`, `batch-step`, `batch-reader`, `batch-processor`, `batch-writer`) with literal names and simple references, and a launch fact for `jobLauncher.run(job, params)`. Folders: `support/jvm/spring/batch/{about.yaml,rules.yaml,example/}`. Proof sketch: input `@Bean Job ordersJob(JobRepository r, Step ordersStep) { return new JobBuilder("ordersJob", r).start(ordersStep).build(); }` and a `StepBuilder("ordersStep", ...).reader(reader).processor(processor).writer(writer)` gives `ordersJob` with `batch-job = ordersJob`, the step with `batch-step = ordersStep` and component facts; lookalike `new JobBuilder(dynamicName, r)` or non-Batch `JobBuilder` gives no fact.

4. **Spring scheduling: numeric constants in `@Scheduled`.** Frequency: 1 real `@Scheduled(fixedRate = CONSTANT)` with a `static final long` constant, currently emits no schedule at all; 10 other private `@Scheduled` forms are listed as covered, 1 further private site is unclassified, and 4 public Spring forms are covered. Bounded task: resolve a `static final` numeric constant in the same class for Java annotation numeric arguments used by `@Scheduled`; an unknown, external or non-final constant still gives no schedule. Folders: `src/languages/java/` annotation-argument value extraction and `support/jvm/spring/scheduling/example/`. Proof sketch: input `static final long RATE = 300_000L; @Scheduled(fixedRate = RATE) void refresh() {}` gives schedule `every 300000 ms` with `TRIGGERS` to `refresh`; lookalike `@Scheduled(fixedRate = OTHER.RATE)` (unknown value) and literal `@Scheduled(fixedRate = 5000)` keep their expected result (unknown gives none, literal still `every 5000 ms`).

5. **Spring scheduling: import gate and Quarkus cron provenance.** Frequency: 2 public `scheduler-quickstart` cron schedules attributed to `spring-scheduled-cron` because Spring scheduling rules lack a `from` import gate; all 8 public schedules have correct names and `TRIGGERS`. Bounded task: add `from: [org.springframework.scheduling.annotation]` to the Spring scheduling rules and add the matching Quarkus `@Scheduled(cron = ...)` rule in `support/jvm/quarkus/scheduler/` so those two schedules move to a Quarkus rule id without losing any node or link. Folders: `support/jvm/spring/scheduling/rules.yaml`, `support/jvm/quarkus/scheduler/rules.yaml`, both `example/`s. Proof sketch: a file importing `org.springframework.scheduling.annotation.Scheduled` keeps `spring-scheduled-*` ids; a file importing `io.quarkus.scheduler.Scheduled` with `cron = "0 15 10 * * ?"` gives `every`/cron under `quarkus-scheduled-*` ids; no file changes its schedule name or `TRIGGERS` destination.

6. **Spring Integration flows: annotations and channels.** Frequency: 0 in all three repositories (no real use observed), so this ranks last among real-code gaps; current no `support/jvm/spring/integration/`. Bounded task: new `support/jvm/spring/integration/` rules for `@Gateway(requestChannel = "...")` (publisher) and `@ServiceActivator(inputChannel = "...")`/`@Transformer(inputChannel = "...")`/`@Splitter(inputChannel = "...")` (subscribers), with literal channel names only; dynamic placeholders give nothing. Folders: `support/jvm/spring/integration/{about.yaml,rules.yaml,example/}`. Proof sketch: input `@Gateway(requestChannel = "orders") void send(Order o)` gives `send -PUBLISHES_TO-> orders`; `@ServiceActivator(inputChannel = "orders") void handle(Order o)` gives `handle -SUBSCRIBES_TO-> orders`; lookalike `@ServiceActivator(inputChannel = "${queue}")` and a non-Spring annotation with the same simple name give nothing.

7. **Spring Cloud Gateway routes.** Frequency: 0 in all three repositories (no Spring Cloud Gateway code or config observed); current no `support/jvm/spring/gateway/`. Bounded task: new `support/jvm/spring/gateway/` for literal `spring.cloud.gateway.routes` YAML (`id`, `uri`, `predicates: Path=/api/**`, optional `StripPrefix`), emitting a route fact on the config file node named by id with literal path and uri; placeholder uri or non-gateway YAML gives nothing. Folders: `support/jvm/spring/gateway/{about.yaml,rules.yaml,example/}`. Proof sketch: input `spring.cloud.gateway.routes: [{id: api, uri: http://backend, predicates: ["Path=/api/**"]}]` gives a file-node fact `gateway-route = api path=/api/** uri=http://backend`; lookalike `uri: ${BACKEND_URL}` and another YAML root give no fact.

Not ranked: **OpenFeign**. No `@FeignClient` exists in the three sampled repositories, so there is no observed gap to rank. The existing `support/jvm/spring/openfeign` rule covers the class-path plus method-mapping form in its example; inherited Feign interfaces, multiple path values in one mapping, and `@FeignClient(url = ...)` are unverified and should wait for a real repository before a task. `initialDelay` on `@Scheduled` (one private site) is also only a partial-form note: the schedule and trigger are already found, so no missing link is counted.
