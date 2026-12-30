# Lessons from an evaluation: what a new language or technology must answer

These lessons come from an A/B evaluation on a large PHP/Drupal 7 repository: 15 questions were answered with grafel and without it (plain search and reading). Keep this list when adding a language, framework, library or service: most failures were not wrong links, they were missing evidence and answers that sounded more certain than the static graph can be.

## What the evaluation showed

- Grafel never contradicted the architecture on the core questions.
- It helped most on call chains, blast radius/impact, coupling density, end-to-end source, and producer/consumer inventories.
- Plain search/reading won where the answer was in documentation, prose, or runtime/product state: business-flow counts, permission matrices, test hotspot lists.
- Several misses were answer-shape problems that any language can have: sampled code without a way to read the omitted lines, a field or constant shown as an empty header, a zero-caller answer that sounded like "unused", and tools accepting a `kind` that belongs to another model.
- Dynamic dispatch (`new $variable()`, `__call`, hook invocation, theme wrappers, runtime callbacks) is not a static edge. Resolve literal names when cheap; otherwise say that the edge is not traced.

## Generic lessons (all languages and technologies)

1. **A zero is a statement about the graph, not about the program.** `0 callers`, "nothing uses it" and `impact` must say "no static link" and name the usual untraced mechanisms (framework hooks, routes, reflection, dependency injection, string dispatch), with `grep`/`Read` for verification. MCP tool descriptions and instructions must state the static-only scope and the non-goals before an agent plans around them.
2. **Never hide omitted evidence.** If `show` samples a long body, say how many lines were omitted and give the exact file range to read. If a field, constant or enum value was extracted, show its declaration line and literal value. Repeating the file's syntax-error note in every answer that shows code (or lists symbols) avoids calm answers over incomplete input.
3. **Validate the tool's scope.** A tool that compares infrastructure stages must not return staged infrastructure resources as `unknown` for a business-process kind; it should refuse that kind and state its scope. `find` for a concept word that is not a symbol should say what grafel indexes (symbols, routes, tables, queues) instead of returning unrelated nearest names.
4. **Framework registration tables are part of a technology.** Route decorators, menu arrays, service registration, event subscribers, DI bindings, annotations/attributes, config manifests and CLI registration are how the framework finds code. Model literal tables into endpoints/handlers/callbacks/dependencies. For new technologies, list these registration forms before adding rules: if they are not modelled, say they are not traced.
5. **Manifests are cheap static facts.** Parse each language's manifest files and expose declared dependencies/references separately from observed call edges. Label which are declared and which are inferred from calls.
6. **Literal dynamic dispatch is worth a narrow rule.** Literal function names, class-and-method callable arrays and literal variable function names can link to their target. A variable, parameter, reflection or magic method stays unresolved: no guessed link, and the answer says why it is unresolved.
7. **Some questions belong to grep, Read, docs or product knowledge.** Do not infer business-flow counts or taxonomy, documentation inventories, runtime configuration and live permissions, host/OS/TLS/runtime failure modes, cross-repository product semantics or "most critical" rankings. Grafel may count observable structural things when their definition is explicit (for example statically registered HTTP endpoints, tables or queues).

## Checklist when adding a language, framework or technology

Before starting work on a new technology, evaluate it on a real repository and classify each question:

- where grafel gives the structural answer without an error,
- where it matches plain search/reading on structural questions,
- where reading/prose is better,
- which miss is a wrong/missing edge, and which is an answer-honesty or evidence-type gap.

Then check the generic and technology-specific gaps:

- [ ] Is `show` honest about sampled bodies, field/constant values and syntax-error notes?
- [ ] Do `callers`, `impact`, `flow` and MCP descriptions say "static link only" and name the main untraced mechanisms?
- [ ] Do `stages` / `find` / other tools refuse kinds and concept words outside their model and point to the right tool?
- [ ] Which registration tables does the technology use (routes/menus, DI, events/hooks, annotations, manifests)? Are literal entries endpoints/handlers/dependencies?
- [ ] Are manifest files parsed, with declared dependencies distinguished from observed call edges?
- [ ] Are literal callables linked, and dynamic dispatch left unresolved and explained?
- [ ] Are the genuine non-goals written down so no agent treats the graph as a runtime or documentation oracle?

Add the discovered gaps as tasks by `docs/plan/technologies.md`; keep the generic output/honesty fixes in the questions/MCP layer so every new technology inherits them.

## A second evaluation pass added these lessons

A later pass (new questions on the same PHP/Drupal 7 repository plus a second Java repository) confirmed the failures above and found more of the same kind:

- **Long bodies need a window and a filter, not only an omission count.** When `show` samples a long array/config export, the reader must be able to ask for a line range or matching lines with context and real line numbers; otherwise a sampled export looks authoritative while hiding the important keys (menu items, permission-role lists, SQL seeds). Task T1092 extends T1086.
- **Unresolved sites deserve a bounded hint.** When a method has zero static callers because callers dispatch through a queue, interface, reflection or magic member, `callers`/`impact` can name the same-name unresolved call sites as candidates *not links*. Keep the edge unresolved and label it. Task T1093.
- **Give agents a bounded context pack.** A first-class `pack` answer with capped body, callers, callees, impact and tests (no full flow dump) is more useful than an unbounded recipe. Task T1094.
- **Test entry points and framework tags are graph facts.** A production function reached through a test helper should list the public test entry point in `impact`; test group tags in docblocks can be shown. Markdown hotspot catalogs remain docs SSOT. Task T1095.
- **Query ergonomics matter.** `modules` with an inline folder list (instead of a temporary file) keeps scoped questions usable; unknown folders must say so. Task T1096.
- **One MCP process serves the folder in its config.** Switching indexed repositories requires updating the config, reconnecting/authenticating and smoke-testing a known symbol; a background `serve` is not a client session. Document it with the static-only limits, non-goals and optional status of diagrams. Task T1097.
- **Declarative schedule tables are the next registration form.** Spring/Quarkus annotation schedules work, while Quartz XML/jobreg job tables and `Project_Job_Schedule` SQL seed rows do not produce schedule edges or cron literal links. This is the Java analogue of Drupal `hook_menu`/`.info`; it needs a split task because it spans XML/SQL extraction and Java handler linking.
- **Diagrams and prose are not graph facts.** C4 context/containers need product/reverse-engineering docs; grafel is strongest at L3 module coupling and flow evidence. Prefer pasteable implementation packs/fences over Mermaid; diagrams are optional, never gates.

## A third Java live-session delta added these lessons

A later live-session catalogue on the Java repository (no new paired A/B arms) added data-access and config asks:

- **SQL table inventory is a graph-model feature.** Table `READS`/`WRITES` links work only where literal SQL is recognized. Raw JDBC calls, project query helpers, SQL constants built through helper methods, row-DTO `getTableName` patterns and datasource selection are separate extraction/model gaps; parse literal SQL arguments and statically resolvable constants, keep unknown pieces as placeholders, and never claim a complete inventory. Tasks T1110–T1113.
- **Type field lists need literal initializer values.** `show TYPE` printed field names/types/lines but omitted formula IDs, prefixes, codes, cursor names and retry defaults; T1109 extends T1086 from single-field display to the type listing.
- **`flow` is possible static calls, not control flow or order.** Failure paths, fail-open/retry outcomes and runtime conditions need source/Read/docs; state this honestly in MCP/instructions.
- **Config, secrets and ops state are not graph facts.** Appconf/secret values, live scheduled-job rows, runtime cursor/rebuild procedures and pool health stay outside; literal Spring bean refs, non-secret qualifier/key names and code constants can be facts.
- **Datasource association needs explicit bean/qualifier facts.** Literal `@Bean`/`@Qualifier`/XML bean IDs/property keys can link DAO services to datasource names; runtime selection and credential values stay non-goals. Task T1113.

## A post-update retest added these lessons

A post-update retest after the first round of fixes confirmed earlier wins and exposed remaining cross-format registration and output-surface gaps:

- **Declarative schedules can span formats and name spaces.** A handler registry in XML/config may map a schedule name to a handler class, while a database seed or migration maps the same name to a cron or interval. Model the literal name that joins those files; do not assume the job name equals the handler class name, and parse the real XML/config form, not only properties-style key/value entries. Schedule nodes and handler `TRIGGERS` links need the join before answers stop reporting zero schedules. Tasks T1129–T1130.
- **Show and pack must print the facts of non-code entities.** Beans, jobs, schedules and route endpoints carry facts (literal property and reference names, datasource keys, access arguments, job class, cron). If `show` prints only a source line and `pack` only a source excerpt, agents conclude the facts are not indexed. Print a sorted `facts:` block with literal non-secret keys/values and keep excluded secret or dynamic values absent. Task T1134.
- **Literal framework dispatch is a bounded possible-call edge.** A framework invocation with a literal hook name (hook-invoker calls) can name implementations as `MAY_CALL`, not as sure calls. This is the inverse of the registration-table lesson: the implementation side is already a graph fact; the dispatcher side must stay labelled possible and dynamic hook variables stay unresolved. Task T1133.
- **Runtime class names from payloads stay possible, never sure.** When an object is created with a dynamic class expression and its method name is declared by exactly one project interface with implementations, a labelled `MAY_CALL` to the interface method is honest; zero or several matching interfaces stay unresolved. Literal `new` calls remain `CALLS`. Tasks T1131–T1132 cover receiver-type fallbacks (docblock `@return`/`@var`) and this bounded interface might-call.
- **Long arrays and dedicated questions are complementary.** Literal feature/export arrays and long bodies are readable with `show --from/--to`, `show --grep`, and a dedicated permission-to-role question, while a bounded single-symbol `pack` is the first-class context tool. Setup guidance must name these recipes instead of the old unbounded recipe; a zero static schedule count is not proof a job is unscheduled. Task T1136.
- **Multi-symbol and diff review need one shared pack budget.** Single-symbol `pack` is useful, but reviewing several changed symbols should not require repeated independent packs or risk unbounded output. Comma-separated anchors sharing one line budget, with an explicit omitted-anchor count, keep context bounded and honest. Task T1135.
- **Field initializer display must cover the common literal shapes.** After single-line literals work, `show` still misses multiline literal initializers and same-type constant aliases; resolve those literal forms without guessing expressions, calls or cycles. Task T1137.
- **Retest confirmed explicit non-goals.** Countable business-flow/process catalogs, markdown or hotspot test catalogs as first-class graph entities, out-of-repo log/sink edges, ops runbooks/rebuild/cursor state, and live config or secret values remain outside the graph: say "not in graph; use grep/Read/docs". PHPUnit-to-production test links and literal bean/property/datasource facts are graph facts and should be surfaced instead of expanded into these non-goals.

### Checklist additions

- [ ] Are XML/config registration forms parsed in their real syntax, and are cross-file schedule name, class and cron joins modelled?
- [ ] Do `show` and `pack` print literal non-secret facts for beans, jobs, schedules and routes, not only source lines?
- [ ] Can a literal framework hook dispatch reach implementations as `MAY_CALL`, with dynamic names left unresolved?
- [ ] Are docblock return/var types and unique-interface dynamic calls handled as bounded possible edges without guessed links?
- [ ] Does setup guidance name `pack`, `show` windows/grep and the dedicated permission-to-role question, and warn that zero static schedules is not proof of being unscheduled?
- [ ] Do multiline literal and same-type constant alias field initializers display values, while expressions/calls stay empty?

## Related backlog tasks (evaluation plan: 45 tasks)

Generic answers, MCP guidance and output honesty (12): **T1085**, **T1086**, **T1087**, **T1092**, **T1093**, **T1094**, **T1096**, **T1097**, **T1134**, **T1135**, **T1136**, **T1137**.
- **T1085** — answers and MCP descriptions say what the static graph cannot see.
- **T1086** — `show` reports omitted lines/file range, field/constant declarations and syntax notes.
- **T1087** — `stages` validates its infrastructure-only scope; `find` explains concept words outside the graph.
- **T1092** — `show --grep` / `--from --to` line window and filter for long bodies.
- **T1093** — `callers`/`impact` name bounded same-name unresolved call sites as non-links.
- **T1094** — bounded `pack` context question/CLI/MCP tool.
- **T1096** — `modules --folders A,B` inline folder list.
- **T1097** — `docs/setup.md` multi-repo MCP switching, honest static limits and optional diagrams.
- **T1134** — `show` and `pack` print sorted non-secret facts of non-code entities (beans, jobs, schedules, routes).
- **T1135** — `pack` accepts several comma-separated anchors under one shared line budget.
- **T1136** — `docs/setup.md` guidance names `pack`, `show` windows/grep, `roles`, and zero-schedule static limits.
- **T1137** — `show TYPE` field lists resolve multiline literals and same-type constant aliases.

PHP/Drupal 7 capabilities and test evidence (10): **T1088**, **T1119**, **T1120**, **T1090**, **T1126**, **T1124**, **T1125**, **T1131**, **T1132**, **T1133**.
- **T1088** — Drupal 7 `hook_menu` literal arrays become endpoints/callbacks.
- **T1119** — Drupal 7 `.info` module metadata and declared dependencies.
- **T1120** — Drupal 7 `module_exists` calls record optional module references (after T1119).
- **T1090** — PHP literal function names and callable arrays link to their targets (after T1120).
- **T1126** — PHP public test entry facts for PHPUnit test methods (after T1093/T1086).
- **T1124** — PHP `impact` lists public test entry points through helpers (after T1126/T1093/T1086).
- **T1125** — PHP `show` prints PHPUnit group tags from docblocks (after T1124).
- **T1131** — PHP docblock `@return`/`@var` types resolve call receivers (after T1090).
- **T1132** — PHP dynamic new-object call links a unique interface method as `MAY_CALL` (after T1093/T1090).
- **T1133** — Drupal 7 literal hook dispatch calls link implementations as `MAY_CALL` (after T1120).

Split future capabilities (11): **T1118**, **T1122**, **T1123**, **T1117**, **T1115**, **T1099**, **T1100**, **T1101**, **T1102**, **T1129**, **T1130**.
- **T1118** — Java: Quartz XML job parser and raw job facts.
- **T1122** — Java: Quartz XML input loader over indexed run files (after T1118).
- **T1123** — Java: Quartz XML jobs emit schedule nodes and facts (after T1122).
- **T1117** — Java: Quartz XML schedules trigger their Java handler methods (after T1123).
- **T1115** — Java: jobreg/properties job entries become schedules (after T1117).
- **T1099** — Java: `Project_Job_Schedule` SQL seed rows become schedules (after T1115).
- **T1100** — Java: Spring XML bean refs and literal datasource properties (after T1099).
- **T1101** — Drupal 7: Features permission-to-role exports become facts (after T1120/T1124/T1125).
- **T1102** — Drupal 7: `roles` question answers permission-to-role grants (after T1101).
- **T1129** — Java: jobreg XML job registry parser and loader facts (after T1100).
- **T1130** — Java: jobreg XML jobs and SQL schedule rows join by literal job name and link handler `TRIGGERS` (after T1129).

Java live-session delta (5): **T1109**, **T1110**, **T1111**, **T1112**, **T1113**.
- **T1109** — `show TYPE` field lists show literal initializer values (after T1086).
- **T1110** — Java: literal SQL arguments to any call link table reads/writes without a library rule (after T1100).
- **T1111** — Java: SQL constant fields built with project helper calls resolve tables (after T1110).
- **T1112** — Java: row DTO literal `getTableName` and project base DAO CRUD link table writes (after T1111).
- **T1113** — Java: literal datasource `@Bean`/`@Qualifier`/XML bean/key facts associate DAO services without secret values (after T1112).

Measurement and memory (7): **T1083**, **T1103**, **T1104**, **T1105**, **T1106**, **T1127**, **T1128**.
- **T1083** — expose measures through a CLI command and MCP tool.
- **T1103** — PHP `facts php` stays under 150 MB.
- **T1104** — PHP `resolve php` and total index peak stay under 150 MB (after T1103).
- **T1127** — Java deterministic resolve-java memory benchmark (after T1100).
- **T1128** — Java `resolve java` memory reduction to 205 MB (after T1127).
- **T1105** — Java `resolve java` first reduction under 180 MB (after T1128).
- **T1106** — Java `resolve java` and total index peak stay under 150 MB (after T1105).

T1084 (`PHP memory`) and T1091 (`Java memory`) were split into T1103/T1104 and T1105/T1106 after two 10-minute timeouts and marked dropped. T1098 (combined Quartz XML+jobreg schedules) was split into T1114/T1115 after two 10-minute timeouts and marked dropped. T1114 timed out twice and was split into T1116/T1117; T1116 timed out again and was split into T1118 (parser unit tests) and T1117 (graph integration), then T1117 timed out twice and was split into T1121 (XML inputs and schedule facts) and T1117 (handler `TRIGGERS` links); T1121 timed out twice and was split into T1122 (XML input loader/unit tests) and T1123 (schedule nodes/facts), with T1117 after T1123; dropped predecessors are marked dropped. T1089 timed out twice and was split into T1119 (`.info` metadata/dependencies) and T1120 (`module_exists` references) and marked dropped. T1095 timed out twice and was split into T1124 (`impact` public test entry points) and T1125 (`show` PHPUnit group tags); T1124 timed out twice and was split into T1126 (PHP public test-entry facts) and T1124 (`impact` listing through helpers), with T1125 after T1124. T1105 timed out or failed proof without lowering Java resolve memory; split into T1127 (deterministic benchmark), T1128 (first reduction to 205 MB), and reopened T1105 (final <=180 MB), with T1106 for <=150 MB. A post-update retest added T1129–T1137 for cross-format schedule joins, non-code fact display, multi-anchor pack, setup recipes, PHP docblock/dynamic dispatch and field literal aliases.

Still explicit non-goals (not tasks): config/secret values, live roles/flags, docs/hotspot catalogs, cross-repo semantics, business-flow counts/rankings, unsound dynamic dispatch, out-of-repo log/sink edges, ops runbooks/rebuild/cursor state, C4 L1/L2/product diagrams as gates. Say “not in graph; use grep/Read/docs”.

Use the checklist above for every new language or technology, and revisit these patterns when adding frameworks with registration tables (for example Java annotations/Spring wiring, Laravel/CodeIgniter route tables, Express/Rails route files, Django signals/views, or message consumers).
