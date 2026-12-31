# Check on real projects: Quarkus scheduler, messaging, config and CDI/build items

Checked 2026-12-31 on the public `quarkus-quickstarts` repository (703 files indexed, Java plus other languages). "True" is read from source with `git grep` and by reading the files, never from grafel. Main counts are Java files under `src/main` (`src/test` is noted separately). One annotation or call is one line; modules are top-level project folders. "Found" is read from a fresh index of the checkout.

## Commands (every number)

```sh
. tools/env.sh
Q=<quarkus-quickstarts checkout>
T=<temp index dir>
GRAFEL_METRICS=0 ./grafel index "$Q" "$T/quarkus"

# Main lines / files / modules for each annotation
for p in '@Scheduled' '@Incoming' '@Outgoing' '@Channel' '@Blocking' '@Broadcast' \
  '@ConfigProperty' '@Inject' '@ApplicationScoped' '@RequestScoped' '@Singleton' \
  '@Observes' '@Produces' '@PostConstruct' '@PreDestroy' '@Startup' \
  '@RegisterForReflection' '@QuarkusMain'; do
  printf '%s lines=%s files=%s modules=%s\n' "$p" \
    "$(git -C "$Q" grep -nE "$p" -- '*.java' | grep -v '/src/test/' | wc -l | tr -d ' ')" \
    "$(git -C "$Q" grep -lE "$p" -- '*.java' | grep -v '/src/test/' | wc -l | tr -d ' ')" \
    "$(git -C "$Q" grep -lE "$p" -- '*.java' | grep -v '/src/test/' | sed 's#/.*##' | sort -u | wc -l | tr -d ' ')"
done
git -C "$Q" grep -nE '@Scheduled' -- '*.java' ':!*/src/test/*' | wc -l  # 8: 4 Quarkus, 4 Spring
git -C "$Q" grep -nE '@ConfigProperty' -- '*.java' | grep -c '/src/test/'  # 6 test uses
git -C "$Q" grep -nE '(quoteRequestEmitter|emitter)\.send\(' -- '*.java' ':!*/src/test/*' | wc -l  # 7 calls
git -C "$Q" grep -lE 'jakarta\.enterprise\.inject\.Produces' -- '*.java' | wc -l  # 3 files; 7 CDI @Produces methods
git -C "$Q" grep -nE '@Observes' -- '*.java' ':!*/src/test/*' | sed -E 's/.*@Observes +([A-Za-z0-9_]+).*/\1/' | sort | uniq -c
git -C "$Q" grep -nE '@BuildStep|@Recorder|BuildItem|SyntheticBeanBuildItem|AdditionalBeanBuildItem' -- '*.java' | wc -l  # 0
git -C "$Q" grep -nE '@ConfigMapping|@ConfigRoot|@ConfigItem|@ConfigGroup' -- '*.java' ':!*/src/test/*' | wc -l  # 0
git -C "$Q" grep -lE 'quarkus-extension-maven-plugin|quarkus-extension-processor' -- 'pom.xml' | wc -l  # 0

sqlite3 "$T/quarkus/graph.db" "select s.extra,count(*) from link l join node s on s.id=l.src join node d on d.id=l.dst where s.kind=12 group by s.extra order by s.extra;"
# quarkus-scheduled-every 2; spring-scheduled-cron 4; spring-scheduled-fixed-rate 2
sqlite3 "$T/quarkus/graph.db" "select count(*) from node where kind=8;"  # 12 shared topic nodes
sqlite3 "$T/quarkus/graph.db" "select l.kind,count(*) from link l join node d on d.id=l.dst where d.kind=8 group by l.kind;"  # 7|16 SUBSCRIBES_TO, 8|18 PUBLISHES_TO
sqlite3 "$T/quarkus/graph.db" "select count(*) from fact where key='config-key';"  # 0
sqlite3 "$T/quarkus/graph.db" "select ft.value,count(*) from fact ft where ft.key='called by' group by ft.value;"
# Spring, at the start | 6 (5 @PostConstruct in Quarkus plus 1 Spring @Bean)
# Spring, at the end | 1 (Quarkus @PreDestroy)
```

Counted by reading, without a command: the 4 Quarkus schedules and 8 total schedule links; the 34 messaging links and their directions; the 38 config-property injections; the CDI scopes, observers, producers and lifecycle annotations below.

## Counts

### Quarkus scheduler

| Form | True (main) | Found in graph | Missing / wrong | Current support |
|---|---:|---|---|---|
| `@Scheduled(every = ...)` | 2 uses, 2 modules | 2 schedule nodes, 2 `TRIGGERS` | 0 / 0 | `support/jvm/quarkus/scheduler/` (`quarkus-scheduled-every`) |
| `@Scheduled(cron = ...)` | 2 uses, 1 module (1 literal, 1 `{cron.expr}`) | 2 schedule nodes, 2 `TRIGGERS` | 0 / 0 | matched by `support/jvm/spring/scheduling/` (`spring-scheduled-cron`); no Quarkus cron rule |
| `@Scheduled(identity = ...)` | 1 use, 1 module | 1 `identity` fact | 0 / 0 | `support/jvm/quarkus/scheduler/` |
| Spring `@Scheduled` in `spring-scheduled-quickstart` (lookalike/overlap) | 4 uses, 1 module | 4 schedule nodes, 4 `TRIGGERS` | 0 / 0 | `support/jvm/spring/scheduling/` |

All 4 Quarkus schedules and all 4 Spring schedules are found with the right method and line. The two Quarkus `cron` schedules are found only because the Spring cron rule has no `from` package guard; their rule id and support provenance are Spring. `@Scheduled(delayed = ...)`, `concurrentExecution` and `skipExecutionIf` do not occur in this corpus.

### Reactive messaging

| Form | True (main) | Found in graph | Missing / wrong | Current support |
|---|---:|---|---|---|
| `@Incoming` method | 8 uses, 8 modules | 8 `SUBSCRIBES_TO` | 0 / 0 | `support/jvm/microprofile/reactive-messaging/` |
| `@Outgoing` method | 11 uses, 9 modules | 11 `PUBLISHES_TO` | 0 / 0 | `support/jvm/microprofile/reactive-messaging/` |
| `@Channel` `Emitter` / `MutinyEmitter` field | 7 uses, 7 modules | 7 `PUBLISHES_TO` (class -> topic) | 0 / 0 | `support/jvm/microprofile/reactive-messaging/` + `library.yaml` |
| `@Channel` `Multi` field | 8 uses, 8 modules | 8 `SUBSCRIBES_TO` (class -> topic) | 0 / 0 | `support/jvm/microprofile/reactive-messaging/` + `library.yaml` |
| `Emitter.send` / `MutinyEmitter.send` caller | 7 calls, 7 modules | 0 function -> topic links | 7 / 0 | none; only the class -> topic field link and `CALLS` to outside `send` |
| `@Blocking` (auxiliary) | 20 uses, 12 modules | no link expected | 0 / 0 | not modeled |
| `@Broadcast` (auxiliary) | 1 use, 1 module | no extra link expected | 0 / 0 | not modeled; its `@Outgoing` method is linked |

The 34 annotation/field links (16 `SUBSCRIBES_TO`, 18 `PUBLISHES_TO`) cover every one of the 34 source links in the established messaging count: 0 missing, 0 wrong. They land on 12 shared topic nodes. The 7 `.send()` calls are real messaging sites but the graph has no function-level `PUBLISHES_TO` link for them.

### Config and config mappings

| Form | True (main) | Found in graph | Missing / wrong | Current support |
|---|---:|---|---|---|
| `@ConfigProperty(name = "...")` | 38 uses, 28 files, 17 modules (+6 test uses) | 0 config facts, 0 links | 38 / 0 (if counted as config-key facts) | none |
| `@ConfigMapping` | 0 | 0 | — | none |
| `@ConfigRoot` / `@ConfigItem` / `@ConfigGroup` | 0 | 0 | — | none |
| `ConfigProvider.getConfig().getValue(...)` | 1 use, 1 module | 0 config facts/links | 1 / 0 | none |
| Spring `@ConfigurationProperties` (lookalike) | 1 use, 1 module | value follower only, no graph fact | — | `src/systems/values/` (not a config-link rule) |

The graph has 28 file-level `datasource-key` facts on `application.properties` files, but no general `config-key` fact and no fact or link from the 38 `@ConfigProperty` injections. No `@ConfigMapping` form is present in this corpus, so config-mapping support itself cannot be ranked from real use here.

### CDI and build items

| Form | True (main) | Found in graph | Missing / wrong | Current support |
|---|---:|---|---|---|
| `@Inject` field/constructor | 143 uses, 112 files, 67 modules | calls through declared field/constructor types resolve; no annotation fact | 0 call links / no fact | Java linker; example `examples/java/cdi-injected-fields/`; no support folder |
| `@ApplicationScoped` | 97 uses, 97 files, 58 modules | 0 scope facts | 97 / 0 | none |
| `@RequestScoped` | 4 uses, 4 modules | 0 scope facts | 4 / 0 | none |
| `@Singleton` | 3 uses, 3 modules | 0 scope facts | 3 / 0 | none |
| `@PostConstruct` | 5 uses, 5 files, 5 modules | 5 `called by` facts, value `Spring, at the start` | 0 / 5 provenance | `support/jvm/spring/context/` (no package guard; wrong framework name for Quarkus) |
| `@PreDestroy` | 1 use, 1 module | 1 `called by` fact, value `Spring, at the end` | 0 / 1 provenance | `support/jvm/spring/context/` (same issue) |
| `@Observes` | 28 uses, 23 files, 15 modules: 20 `StartupEvent`, 5 `ShutdownEvent`, 2 `Router`, 1 `Filters` | 0 event/lifecycle facts or links | 28 / 0 | none |
| CDI `@Produces` | 7 methods, 3 files, 3 modules | 0 bean/producer facts or links | 7 / 0 | none (raw `@Produces` also matches 142 JAX-RS uses, not CDI) |
| `@Startup` | 2 uses, 2 modules | 0 facts | 2 / 0 | none |
| `@RegisterForReflection` | 17 uses, 16 files, 11 modules | 0 facts | 17 / 0 | none (build-time annotation, no graph relation) |
| `@QuarkusMain` | 1 use, 1 module | 0 facts | 1 / 0 | none |
| `@BuildStep` / `@Recorder` / `BuildItem` classes / `SyntheticBeanBuildItem` / `AdditionalBeanBuildItem` | 0 | 0 | — | none; no extension deployment modules in this corpus (`quarkus-extension-maven-plugin` in 0 POMs) |

The existing CDI field-call coverage is real: calls on `@Inject` fields resolve by declared type, as in `examples/java/cdi-injected-fields/`. There is no framework support folder for CDI annotations themselves. Build-step and build-item forms are absent from `quarkus-quickstarts`, so no build-item gap is ranked.

## Ranked gaps

1. **Quarkus config property keys (`@ConfigProperty`).** 38 main uses in 17 modules (28 files), plus 6 test uses. Goal: a literal `@ConfigProperty(name = "...")` gives a `config-key` fact on the enclosing type, one semicolon-joined value per key, for field and constructor-parameter injection. Folders: new `support/jvm/microprofile/config/` (`about.yaml` with `org.eclipse.microprofile.config.inject`, `rules.yaml`, `example/`); emit the fact through the Java linker's annotation pass if the rule engine cannot put a field fact on the type (reuse the literal-scanning shape of `src/languages/java/link/spring_datasource.blood`). Proof sketch: `GreetingResource` with `@ConfigProperty(name="greeting.message")`, `@ConfigProperty(name="greeting.suffix", defaultValue="!")`, `@ConfigProperty(name="greeting.name")` -> `fact GreetingResource config-key = greeting.message;greeting.suffix;greeting.name`; `DBInit(Pool client, @ConfigProperty(name="myapp.schema.create") boolean create)` -> fact on `DBInit`; `@ConfigProperty` without import, dynamic/placeholder key, and secret-like key names give nothing; no link to the `.properties` file in this task. Existing `datasource-key` facts stay unchanged.

2. **CDI scopes on types (`@ApplicationScoped`, `@RequestScoped`, `@Singleton`).** 104 main uses in 58 + 4 + 3 module occurrences (97 + 4 + 3 lines). Goal: each class annotation from `jakarta.enterprise.context` or `jakarta.inject` gives the simple scope name as a `scope` fact on the type. Folders: new `support/jvm/jakarta/cdi/` (`about.yaml`, `rules.yaml`, `example/`). Exact package guards keep JAX-RS `@Produces` and same-named lookalikes out. Proof sketch: `@ApplicationScoped class Foo` -> `fact Foo scope = ApplicationScoped`; `@RequestScoped` -> `RequestScoped`; `@Singleton` -> `Singleton`; `@Dependent` absent in this corpus; a class named `ApplicationScoped` without the annotation gets nothing. This is support-only and small.

3. **CDI lifecycle provenance and observers (`@PostConstruct`, `@PreDestroy`, `@Observes`).** 6 lifecycle annotations are already found but labelled `Spring, at the start/end` by `support/jvm/spring/context/rules.yaml`; 28 `@Observes` uses (20 `StartupEvent`, 5 `ShutdownEvent`, 3 other events) are not found. Goal: `@PostConstruct` / `@PreDestroy` from `jakarta.annotation` in Quarkus apps give `called by = CDI, at the start` / `CDI, at the end`, while Spring apps keep `Spring, at the start/end`; `@Observes StartupEvent` / `ShutdownEvent` from `io.quarkus.runtime` give the same start/end facts from `support/jvm/jakarta/cdi/`. Folders: `support/jvm/jakarta/cdi/` plus moving the shared annotations out of the Spring context table without losing Spring's label (note `jakarta.annotation` is already claimed in `support/jvm/spring/context/about.yaml`); for observers, a small Java extractor/note change to attach a parameter annotation to its method (today parameter annotations are not method notes). Proof sketch: `DBInit.onStart(@Observes StartupEvent ev)` -> `fact DBInit.onStart called by = CDI, at the start`; `PriceConsumer.onStop(@Observes ShutdownEvent ev)` -> `CDI, at the end`; `@PostConstruct` in a Quarkus resource -> `CDI, at the start`, not Spring; `@PostConstruct` / `@PreDestroy` in a Spring class stay `Spring, at the start/end`; `@Bean` stays `Spring, at the start`; `@Observes Router` / `Filters` are not classified as startup events; a method with no body and a lookalike annotation from another package give nothing.

4. **Reactive messaging `Emitter.send` caller attribution.** 7 calls in 7 modules (`quoteRequestEmitter.send`, `emitter.send`) have only a class -> topic `PUBLISHES_TO` link and a `CALLS` to outside `send`; no function -> topic link. Goal: a call of `Emitter.send` or `MutinyEmitter.send` on a field/parameter annotated `@Channel("x")` adds `PUBLISHES_TO` from the enclosing function to the same shared topic `x`, at the call line. Folders: `support/jvm/microprofile/reactive-messaging/` (`rules.yaml`, `library.yaml`, `example/`) plus the field-to-topic lookup needed for a receiver field. Proof sketch: `@Channel("quote-requests") Emitter<String> quoteRequestEmitter; void create() { quoteRequestEmitter.send("x"); }` -> `create -PUBLISHES_TO-> quote-requests`; two emitter fields in one class must target their own topic, not both; a `Multi` field has no `send`; `send` on an unannotated `Emitter` and a dynamic channel name give nothing; existing 34 field/method links stay unchanged.

5. **Quarkus scheduler cron rule and package guard.** 2 Quarkus `@Scheduled(cron = ...)` uses in 1 module are found with rule id `spring-scheduled-cron` because the Spring rule has no `from` guard; no Quarkus cron rule exists. Goal: add `quarkus-scheduled-cron` to `support/jvm/quarkus/scheduler/rules.yaml` with `from: [io.quarkus.scheduler]` and add `from: [org.springframework.scheduling.annotation]` to the Spring scheduling rules. Folders: `support/jvm/quarkus/scheduler/` and `support/jvm/spring/scheduling/`. Proof sketch: `@Scheduled(cron="0 15 10 * * ?")` imported from `io.quarkus.scheduler` -> `quarkus-scheduled-cron` and `TRIGGERS`; the same annotation imported from Spring -> `spring-scheduled-cron`; a same-named annotation from another package gives no schedule; existing `every` and `identity` results stay unchanged.

Not ranked from this corpus: `@ConfigMapping` / `@ConfigRoot` / `@ConfigItem` / `@ConfigGroup` (0 uses), Quarkus build steps and build items (0 uses, 0 extension POMs), and `@RegisterForReflection` / `@QuarkusMain` (17 + 1 uses, no link target in the current graph). They need another real repository before a bounded task is justified.
