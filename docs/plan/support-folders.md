# One folder for each technology (owner, 2026-12-26)

Decided with the owner; it replaces the flat rules/ tables and examples/, and splits code that has grown too large. Built: support folders for C#, Go, Java/JVM, PHP, Python and TypeScript, AWS by service, and the data/file technologies (JasperReports, Pentaho, SQL); Angular (`typescript/angular/`), the SQL client libraries (`typescript/data/`, `python/data/`, `csharp/data/`, `go/data/`, `jvm/data/`) and the other web and messaging libraries are in `support/` too. The tree under "Form" is the intended layout, not a list of folders that all exist yet. `docs/map.md` item 10 lists the current YAML sources and generated tables.

## Why
- rules/cdk/aws.json has 1,264 lines, rules/python/library.json 313. One service, SQS, stands in four files: the CDK, the SDK, CloudFormation and queues.
- src/languages/python/link_nodes.blood has 2,841 lines: Django, SQLAlchemy, Flask and FastAPI came together there. Five other files are over 1,500.
- Most conflicts between agents were in such shared files.
- JSON came in with the proof of concept, which had no reader for YAML. Nobody decided it; the draft said strict YAML.

## Form
```
support/
  jvm/                        for Java, Kotlin, Scala
    spring/                   framework.yaml, then what works only with Spring:
      mvc/  data/  security/  kafka/  events/  scheduling/  openfeign/
    quarkus/
      panache/  scheduler/
    jakarta/                  specifications: persistence/  rest/  cdi/  validation/  servlet/  messaging/
    microprofile/             rest-client/  reactive-messaging/  config/
    data/hibernate/  data/jooq/
    build/gradle/  build/maven/
  java/language/  kotlin/language/  kotlin/web/ktor/
  go/language/  go/std/        http/  sql/
  go/data/gorm/
  typescript/nest/web/  typescript/data/typeorm/  typescript/data/mongoose/
  csharp/web/aspnet/  csharp/web/wolverine/
  python/language/
    django/                   orm/  rest-framework/
    web/flask/  data/sqlalchemy/
  cloud/aws/                  common/  sqs/  lambda/  dynamodb/  and the ways to describe them in its folder: cdk.yaml, cloudformation.yaml
  infra/                      terraform/  docker/  kubernetes/
  messaging/                  kafka/  rabbitmq/  what a topic or queue is; each client library is with its language
  data/                       sql/  redis/
  api/                        openapi/  graphql/
```
A folder of a technology: about.yaml (type, packages it is recognized by, uses), rules.yaml, example/, and code if it needs its own.
A service of a cloud has cdk.yaml instead of rules: the sections of the CDK table (classes, methods, values, names, ignore, limits, wrapper_settings), which all services of one provider make into rules/cdk/<provider>.json. A key that two services give stops the build, with both places. A service's CloudFormation types and SAM events are in its `cloudformation.yaml` (`types`, `events`); all of them make one table, rules/documents/cloudformation.json. A type that two services give stops the build, with both places. A service's Terraform resource types are in its `terraform.yaml` (`types`), all made into rules/documents/terraform.json; a type that two services give stops the build, with both places.
library.yaml (or library-<subject>.yaml when it grows over 200 lines) gives the library types of its language: a name and its params, extends and methods. All such files of one language make rules/<language>/library.json; a name that two files give stops the build, with both places. offers.yaml gives the route calls a framework answers (modules, apps, routers, methods, route, mount, group, groups, handler_args, params and the other key of the offers table); all such files make rules/needs/offers.json in reverse folder path order, and a module that two folders give stops the build, with both places. http.yaml gives the value follower's rules of an HTTP client, a queue or an index store (modules, kinds, types, clients, gates, new, rest, stores); all such files and the gates of queues.yaml and offers.yaml make rules/needs/http.json. A folder without a gates list takes its packages from about.yaml; a gates list is used as written, for gates that are not the package name or differ from it. support/common/values.yaml gives the words that belong to no library (verbs, encode, string_keep, string_arg, env_calls, side_folders, wrappers). calls.yaml gives a cloud service's SDK operations and words (`gates`, `operations`, `aliases`, `document_client`, `handles`, `handle_ops`, `client_files`, `templates`, `listeners`); what all services share stands in support/cloud/<provider>/common/calls.yaml, and all of them make rules/calls/<provider>.json. inputs.yaml gives the settings files a language or a framework brings (`names`, `endings`); support/<language>/inputs.yaml holds the language's own, a framework folder names its own files (for example next.config.* in support/typescript/web/nextjs/ and *.routing.yml in support/php/drupal/), and all of them make one row per language in rules/inputs.json. support/common/endings.yaml gives the endings of code no language reads, ending to language, and makes rules/endings.json.

## Where does it go? Follow the import
The folder of a technology is the owner of the names that the code writes: `jakarta.persistence.Entity` is jvm/jakarta/persistence, `io.quarkus.*.panache` is jvm/quarkus/panache, `org.springframework.data` is jvm/spring/data, `net/http` is go/std/http.
1. The owner is a family (framework, platform, specification, standard library): inside of the family's folder. Otherwise: under its type (web, data, messaging, build, test, infra).
2. In its language; in jvm/ if the languages of a family share it; if it belongs to no language, at the top under what it is: cloud, infra, messaging, data, api. There is no `shared/`: a folder says what a thing is, not who uses it.
3. A specification has the rules, once. Who implements it says `implements: jakarta/persistence` and holds only its own additions and other defaults (`table_name: snake`). Who builds on it says `uses:`. Rules are never copied.
4. Two names of the same thing (javax and jakarta) are one folder with both names. A name claimed by two folders stops the build.
5. One library is one folder, by its main purpose; its rules may give any kind of link. Settings files belong to the one that reads them.
6. Code that one technology needs stays in its folder. When a second one needs it, it moves to src/, named by what it does.
The type stands in about.yaml in every case, so "all that grafel supports for data access" is still one question.

Does it run on its own (Kafka, RabbitMQ, NATS, PostgreSQL, Redis)? Then it stands at the top. Is it only code inside of a program (Spring Data, Celery, SQLAlchemy)? Then with its language, and `uses:` names what it talks to. A client library of NATS for Go is go/messaging/nats with `uses: [messaging/nats]`, so that all languages meet at one node.

One service is one folder, whatever names it: cloud/aws/sqs holds what SQS is called in the SDKs, the CDK, CloudFormation and Terraform. The cdk and cloudformation descriptions of a service stand in its folder; a folder cdk/ or cloudformation/ is not made. terraform/ holds only how such a description is read.

## Rules
1. A folder is found by reading the folders; there is no list to edit. Two of the same name stop the build, with both places.
2. Strict YAML: comments, no anchors or tags, each value is text unless the schema says otherwise; an unknown key or a missing field stops the build with file and line. No small languages inside of values (`register target=0:blueprint prefix=:url_prefix`): named fields.
3. A folder without an example does not load. Its example holds each of its rules (tools/examples.py --rules).
4. Size: a rules file at most 200 lines, a source file at most 800. The check of the branch fails above it; files that are larger today may not grow, and their limit goes down with each split.
5. No name of a framework, library or service in src/. The check looks for the names of the folders there.
6. The tables are put together once when grafel is built, so that many small files cost nothing at run time.
7. The list of what is supported is made from the folders.
8. Everything under `rules/` is generated (including `rules/php/*.json` from `support/php/`, `rules/calls/<provider>.json` from `calls.yaml`, `rules/inputs.json` from `inputs.yaml` and `rules/endings.json` from `support/common/endings.yaml`). Never edit generated JSON; change the YAML under `support/`.

## Examples
Current state: `examples/` has 133 example projects: 72 directly under top-level `examples/<name>/` folders and 61 nested under nine subject folders (`graph/`, `search/`, `changes/`, `values/`, `together/`, `java/`, `python/`, `typescript/`, `go/`). The old `examples/issues/` directory is gone; 65 examples carry `about.md`. `support/` holds 76 technology examples in `support/<path>/example/`.
1. An example of ONE technology goes into its folder: `support/python/web/flask/example/`, `support/cloud/aws/sqs/example/`.
2. What belongs to no single technology stays in examples/, by subject:
```
examples/
  graph/        nodes and links in general, circles, unknown calls
  search/       the order of the results, exact names
  changes/      an edit gives what a new index gives, settings files
  values/       names followed through variables and wrappers
  together/     several languages or services in one project
```
3. The cases from old issues go to where they belong by subject, with a name that says what they show, `flask-factory-routes`; the number of the issue stands in a file `about.md` beside it, with one sentence what the example is for.
4. Before moving: `python3 tools/examples.py --cost` lists what an example shows that no other does. Two that show the same become one. Moving is the moment to have fewer.
5. `tools/examples.py python/web` runs one branch of the tree only, so that a small change needs seconds.

## Order
Current state: the Python and AWS steps are built; Angular, SQL and the client data libraries are in `support/`, and `src/languages/java/` and `src/languages/typescript/` are grouped into subject folders (`extract/`, `link/`, `nodes/`, `sql/`, `types/`; `extract/`, `link/`, `routes/`, `state/`, `data/`, `values/`, `modules/`; see `docs/map.md`, "Source folders"). For anything else: one technology at a time, and after each step the graph of all examples and of the big repository is the same.
