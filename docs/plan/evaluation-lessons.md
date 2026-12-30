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

## Related backlog tasks

Generic (all languages/technologies):
- **T1085** — answers and MCP descriptions say what the static graph cannot see.
- **T1086** — `show` reports omitted lines/file range, field/constant declarations and syntax notes.
- **T1087** — `stages` validates its infrastructure-only scope; `find` explains concept words outside the graph.

PHP/Drupal 7 evidence used for these patterns:
- **T1088** — Drupal 7 `hook_menu` literal arrays become endpoints/callbacks.
- **T1089** — Drupal 7 `.info` metadata, declared dependencies and `module_exists` references (after T1088).
- **T1090** — PHP literal function names and callable arrays link to their targets (after T1089).

Measurement and cost (separate, generic):
- **T1083** — expose measures through a CLI command and MCP tool.
- **T1084** — keep every PHP index step under 150 MB.

Use the checklist above for every new language or technology, and revisit these patterns when adding frameworks with registration tables (for example Java annotations/Spring wiring, Laravel/CodeIgniter route tables, Express/Rails route files, Django signals/views, or message consumers).
