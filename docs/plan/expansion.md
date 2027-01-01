# Depth before width: expanding the technologies we already have

Decided with the owner, 2026-12-30. Before a new language is added, the languages and
technology families already in `support/` are made deeper and more robust: more
frameworks, ORMs, clients, file formats, build tools and tests for Java/JVM, PHP,
TypeScript/JavaScript, C#, Go and Python.

This is milestone 6, "Same languages, wider". Milestone 7, new languages, starts only
after the depth gates below are met. A framework or library still follows
`docs/plan/technologies.md` and lives in its own `support/` folder; a standard (JPA,
JAX-RS, CDI, OpenAPI) lives in its family epic, not in one framework.

## Gate 0: measure and fix before expanding

The pending measurement and optimization work comes first.

1. Finish the open memory task and run **T1015**: fresh index, no-change index, edits and
   the 20 accepted questions on the large repository at the merged commit.
2. Turn its numbers into optimization tasks (at most five, one per measured hotspot,
   avoiding duplicates). A step over 150 MB is the first task. A lost accepted answer is a
   correctness ticket before any optimization or expansion task.
3. Keep those optimization tasks ahead of, or beside, the first expansion wave. Do not
   close an expansion wave if it makes index/edit time, peak memory or accepted-question
   recall worse than the T1015 baseline.

Only after that baseline is recorded do the expansion waves start. Every wave ends with
the same measurement and an entry in `docs/plan/lessons.md`; every framework ends with its
test task and real-repository check before it is called done.

## How a wave is planned

For each family:

1. **Count real use** in a representative public repository (or the owner's repository):
   which packages, annotations, config files, generated endpoints, tables and calls
   actually appear, and how often. Rare forms wait. Private names and paths stay out of
   public docs and tickets.
2. **Try what already works.** Index the repository and list current endpoints, tables,
   links and `show` facts. Existing check documents are the starting inventory:
   `docs/plan/checks/java/java.md`, `docs/plan/checks/java/open.md`, `docs/plan/checks/typescript/node.md`, `docs/plan/checks/python/python.md`,
   `docs/plan/checks/csharp/csharp.md`, `vue.md`.
3. **Score the gaps by use and blast radius.** A gap that changes many calls or tables
   first; a framework's own addition is separate from another framework that implements
   the same standard (JPA/Jakarta, JAX-RS, CDI, OpenAPI, messaging).
4. **Write bounded tasks** using `docs/plan/backlog.md`: a table or literal form first,
   all needed folders named, one support `example/`, a proof that fails before the change
   and passes after, and a real-repository check before merge. 10–30 minutes each; split
   larger forms into reader, link and display tasks.
5. **Run on the second Mac** where the lane is available; use the main Mac only for
   measurements, large private repositories or tasks that need its local checkout.
6. **Close the wave** with the real-repository check, `$BLOOD check`, tests, all examples,
   limits, the T1015 baseline comparison and a lessons update.

## Wave order

### 1. Java/JVM — largest surface first

Existing epics: Spring (T01), JPA/MyBatis and Java data (T02), plus Jakarta, Quarkus,
MicroProfile, Vert.x, Hibernate, jOOQ and build/test tools as their own epics when they
have enough real use.

- **Spring:** MVC/WebFlux endpoints and argument mapping; Data JPA/JDBC/Mongo/Redis and
  repository query methods; Security configuration and annotations; Kafka, RabbitMQ and
  JMS clients; events, integration flows and scheduling; Cloud/OpenFeign/Gateway; Batch;
  Test slices.
- **Jakarta EE standards:** CDI beans/injection/qualifiers, JAX-RS resources and clients,
  Persistence/JPA mapping and queries, Bean Validation, Servlet, Transactions, WebSocket,
  JSON-B.
- **Quarkus:** Panache (Hibernate and MongoDB), RESTEasy Reactive and classic JAX-RS,
  generated REST Data Panache resources, scheduler, reactive messaging, config mappings,
  CDI build items, test profiles.
- **MicroProfile:** REST Client, Config, Reactive Messaging, Health, Metrics, OpenAPI,
  Fault Tolerance.
- **Vert.x:** web router and `@Route` handlers, event bus, reactive SQL clients, service
  proxies.
- **Data and tools:** Hibernate ORM and Reactive mappings, MyBatis mappers/XML,
  jOOQ generated tables and DSL, Flyway/Liquibase, Maven/Gradle modules, JUnit/Mockito,
  Lombok.

### 2. PHP

Existing epics: PHP, the language (V02), Drupal (V03), Laravel (V04), CodeIgniter (V05);
add Symfony/Doctrine and Composer/PHPUnit depth as their own epics when warranted.

- **Laravel:** Eloquent relations, query builder and scopes, container/facades, routing
  and middleware depth, events/jobs/queues, validation/policies, Blade views.
- **Symfony:** DI container/services, routing attributes/YAML, Doctrine ORM/DBAL
  repositories and DQL, Messenger, Console, Validator, Twig, event subscribers.
- **Drupal:** Drupal 8/9/10 services YAML, plugins and attributes, routing YAML, entity
  hooks and event subscribers, config schema; Drupal 7 form API, menu/theme, database
  API and libraries.
- **Shared PHP:** Composer autoload/PSR-4, Doctrine annotations/attributes, PHPUnit
  groups/fixtures, include/require and superglobals.

### 3. .NET / C#

Existing epic: C# frameworks (T09); C# language, data, messaging, test and web folders
already exist.

- ASP.NET Core controllers, minimal APIs, middleware, DI, auth and Razor pages.
- EF Core: `DbContext`/`DbSet`, relationships, fluent configuration, migrations, keys,
  LINQ and raw SQL; Dapper and other data clients.
- Wolverine/MediatR/MassTransit messaging, ASP.NET Identity, System.Text.Json,
  xUnit/NUnit, and the SDKs actually used by the repositories.

### 4. TypeScript / JavaScript

Existing epics: Angular (T03), NestJS (U02), MongoDB/Mongoose (U03), React (U04),
React Native/Expo (U05), Vue (V01), Node/Next/Prisma/TypeORM/SQL drivers (W02).

- Node: Express, Fastify, Koa, Next.js route handlers and server actions.
- Data: Prisma, TypeORM, Sequelize, Drizzle, Knex, Mongoose, SQL clients.
- GraphQL/Apollo, WebSocket/Socket.io, AWS SDK v3, Vite/Webpack, Jest/Vitest.
- React router/query/Redux/forms; Angular RxJS/NgRx/router/forms; Vue router/Pinia/Vuex/
  Nuxt.

### 5. Go

Existing epics: Go frameworks and data (T10), messages (X03), other files (T11).

- `database/sql`, pgx, sqlx, GORM and ent; Gin, Echo, Fiber, Chi and gorilla/mux;
  gRPC/protobuf; Kafka, RabbitMQ and NATS clients; AWS SDK v2; Wire/FX; validation and
  testify.

### 6. Python

Existing epics: Django/DRF/Celery/Channels (U01), FastAPI/Flask/SQLAlchemy (W01).

- Django ORM/migrations/admin/forms and DRF viewsets/serializers/permissions; Celery
  tasks and Channels consumers.
- SQLAlchemy 2/Alembic, Pydantic, async database drivers, pytest fixtures, boto3 and
  messaging clients.

## Definition of done for a framework

- The forms that real repositories use are found, and missing forms are listed with a
  count.
- Its support example holds each form and an edge case that must not link.
- An edit gives the same graph as a fresh index; all examples and limits stay clean.
- The real-repository check reads every new and gone link before merge.
- It has an epic test task, a `docs/plan/lessons.md` entry and a T1015 baseline comparison.
- No new language starts while the current wave still has open real-repository gaps that
  affect accepted answers or the 150 MB step limit.

## First planning tasks

Before implementation tasks are opened:

1. Run T1015 and record the baseline (gate).
2. Write or refresh one check document per wave with real-use counts and a ranked gap
   list; start with Java/JVM, then PHP, then .NET, TypeScript/JavaScript, Go and Python.
3. Add the missing family epics (for example Quarkus, Jakarta EE, MicroProfile, Vert.x,
   Symfony/Doctrine, EF Core/ASP.NET Core depth) only when their check document names
   real forms used by a repository, and give each its first 10–30 minute task.

## Backlog sizing and when to create tasks

Do **not** create expansion implementation tasks until the finish gate and the check
tasks are cleared:

- **Finish gate:** T1106 merged, T1015 measurement run, and any optimization or
  correctness repair tasks it opens are created (a step over 150 MB first; a lost accepted
  answer before expansion).
- **Check tasks:** one bounded inventory task per wave or family is done, naming real
  forms, frequency and ranked gaps. No framework implementation task is opened from a
  guess before its check task says the form is used.

Estimate for the full depth expansion (small, focused, 10–30 minute tasks; no umbrella
tasks): **~330–390 tasks** created wave by wave.

| Area | Small tasks |
|---|---:|
| Gate 0: measurements + optimizations | 2–7 (T1106 + T1015 + up to 5 new optimization tasks) |
| Java/JVM | 120–145 |
| — Spring | 35–45 |
| — Jakarta EE standards | 20–25 |
| — Quarkus | 18–22 |
| — MicroProfile | 10–14 |
| — Vert.x | 10–12 |
| — Hibernate/MyBatis/jOOQ/build/test tools | 25–30 |
| PHP | 45–60 |
| — Laravel | 12–16 |
| — Symfony/Doctrine | 12–16 |
| — Drupal 8–10 | 10–14 |
| — Drupal 7 depth | 4–6 |
| — Composer/PHPUnit/shared PHP | 8–10 |
| TypeScript/JavaScript | 45–60 |
| .NET/C# | 30–40 |
| Go | 25–35 |
| Python | 25–30 |
| Discovery/check docs + epic close tests | 10–20 |
| **Total planned** | **~330–390** |

Creation order after the gate and check tasks:

1. Create the **6–8 check tasks** first; finish them before opening implementation tasks
   for that wave.
2. Start **Wave 1 (Java/JVM)** in batches of **25–40** ranked tasks across Spring, Jakarta
   and Quarkus; after each epic's test task, add the next batch.
3. Keep a **30–45 ready-task buffer** (about 2–3 days of worker capacity), not 140 Java
   tasks at once and not hundreds of unranked tasks.
4. Add later waves only after the previous wave's real-repository check and T1015
   baseline comparison pass.
