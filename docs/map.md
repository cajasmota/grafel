# Map of the code

grafel turns a repository into a graph in one SQLite file and answers questions from it. Each step is a process that ends, so memory follows the largest step and not the sum.

```
files ─► facts ─► link ─► store ─► steps of `cross` ─► join ─► search ─► questions ─► command line, MCP
         one file  one    graph.db  CDK, values,
         at a time language          documents
```

1. `src/command.blood`: the commands that are not questions, as one enum parsed by the standard library. `src/main.blood`: the command line, one call per command and the questions beside the commands. `src/index/steps.blood` runs `grafel index <root> <folder>`: it starts the steps `stage-...` one after the other and keeps a record, so that a run does only what changed. `src/index/log.blood` holds `index.log`, `--details` and the summary line. `src/questions/command.blood` runs a question from the command line. `src/index/hidden.blood` holds the commands only tests and measuring use (`stage-*`, `values-*`) and the `document` reader.
2. `src/core/`: what all share. `files` (which files, by git), `git` (the only place that calls git), `languages` (list, endings and extractor number), with `libs/bloody-treesitter` for tree-sitter (grammars are packs loaded while running), `wire` (bytes), `text` (quoting and text parts), `rules` (loads the framework tables in `rules/`), `emit` (the only door into the graph), `packs`, `sorter`, `types`, `key`.
3. `src/languages/<name>/`: `extract` turns one file into rows of facts; `link*` finds what names and calls mean in this language. `worlds.blood` says each language's properties: which files a small world needs, which names of unread files matter. `src/languages/typescript/value_of.blood` follows a name or expression to the expression behind it, through imports, exports, re-exports, aliases, default exports and constants; routes, navigation and the store use it.
4. `src/facts/`: runs the extraction over all files, keeps what did not change, saves the syntax trees that later steps need, and writes the `entities.facts` and `links.facts` shared by the steps (`step_out`: `put_entity`, `put_link`, `nearest`).
5. `src/link/`: the form that links are written in (`lean.facts`) and its reader; `rules*` applies the tables; `world_*` links a changed file with only the files it needs (the small world) and proves the result.
   `src/steps/`: how a step begins, says what it looked at (`Seen`), and is judged after an edit. One look judges all.
   `src/testkit/edits.blood`: the helper that edit tests use to make a small repository, edit it, index it and compare with a fresh index.
6. `src/systems/`: `cdk/` runs AWS CDK code on values that may be unknown; `values/` is the value follower for HTTP needs and AWS calls to queues, topics, tables, buckets and functions; it also takes the endpoints that `documents/` describes as offers. They read saved trees and never open source files again. `documents/` reads OpenAPI, CloudFormation, Liquibase and HTML templates; `templates/` joins a template to the components, directives, pipes and methods it uses; `files/` joins the SQL tables, views and file names of files that no language reads (JasperReports, Pentaho, SQL scripts, `support/data/jasper-reports/files.yaml`, `support/data/sql/files.yaml`). `terraform/` computes the resources of Terraform root folders with their attributes over variables, tfvars, locals, modules and outputs (`tf_resources`); the `docs` step turns those resources into nodes and links.
7. `src/store/`: `db` (SQLite), `db_graph` (writes graph.db; its `db_schema`, `db_ctx`, `db_digest`, `db_link`, `db_files`, `db_part`, `db_cross`, `db_plan` hold the parts by subject), `db_edit*` (edits it in place), `db_read*` and `mem_graph` (read it), `db_search*` and `search*` (search by words and meaning).
8. `src/questions/`: find, callers, callees, flow-from, cycles, modules, stages, groups of repositories.
9. `src/index/`: the order of the steps and what makes a step unnecessary. A step of `cross` is added in `src/index/systems.blood` and nowhere else: its name in `systems()`, its plan in `plan_of`, its run in `run_system`. `src/mcp/`: the MCP server. `src/c/`: small C parts for search.
10. `support/<language>/<family or type>/<technology>/` (`jvm/` for what Java, Kotlin and Scala share, `cloud/aws/<service>/`): `about.yaml` (name, language, type, packages), `rules.yaml` (what its names mean), `library.yaml` (its types), `cdk.yaml` (a cloud service), `cloudformation.yaml` (its CloudFormation types and SAM events, all made into `rules/documents/cloudformation.json`), `terraform.yaml` (its Terraform resource types, all made into `rules/documents/terraform.json`), `queues.yaml` (a queue library: gate, module, methods, constructors), `example/` with `expected/`. `src/support/` reads them; `tools/build.sh` makes `rules/<language>/*.json`. Written by hand in `rules/`: `calls/`, `needs/`, `documents/`, `inputs.json` (settings files that steps read), `endings.json`.
11. `examples/<subject>/`: what belongs to no single technology. `docs/formats.md`: every format, by section; read only the section you need ("Steps", "The small world", "Rule tables").

## A technology, from small to large
1. Its names mean something known (an endpoint, a table, a topic, a call through a library type): `support/` only, no code.
2. Its files are of a kind that no language reads (a template, a report): a reader in `src/documents/` or `src/systems/documents/`.
3. It joins things of several files or languages and needs a look at the whole graph: a step in `src/systems/`, registered in `src/index/systems.blood`.
Take the smallest that serves. Nodes and links get the kinds and normal forms that exist, so that they join with other languages.

## Commands
- Start every shell with `. tools/env.sh`. `$BLOOD check` (under a second) after each edit; `tools/build.sh` builds `./grafel` (about 4 s); `python3 tools/examples.py NAME` runs one example, without a name all (17 s); `--edit` changes them, and the documents that a step reads (`.html`, `.sql`, `.jrxml`, `.ktr`, `.kjb` with a node or a link), and compares with a new index (about 3 minutes).
- `$BLOOD show grafel.core...` and `grep -n` find things; names are written in full, like `grafel.wire.get_str`. The namespace stands at the top of each file and need not match its folder.
- `docs/blood.md`: what trips people up in Blood.
- `tools/crash.py [--points N]`: kills `grafel index` with SIGKILL at points over a fresh and an edit run on two copied examples, checks that a plain `grafel find` still answers the old or new index (or says there is no index) and that the next `grafel index` rebuilds the fresh graph; a fault exits 1 unless it is named in `KNOWN`, which prints `known: ...`. `--self-test` checks that damage to graph.db is reported. It is not part of the normal checks.
