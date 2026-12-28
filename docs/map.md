# Map of the code

grafel turns a repository into a graph in one SQLite file and answers questions from it. Each step is a process that ends, so memory follows the largest step and not the sum.

```
files ─► facts ─► link ─► systems ─► store ─► questions ─► command line, MCP
         one file  one     CDK, AWS   graph.db
         at a time language calls
```

1. `src/main.blood`: the command line, one call per command. `src/index/steps.blood` runs `grafel index <root> <folder>`: it starts the steps `stage-...` one after the other and keeps a record, so that a run does only what changed. `src/index/log.blood` holds `index.log`, `--details` and the summary line. `src/questions/command.blood` runs a question from the command line. `src/index/hidden.blood` holds the commands only tests and measuring use (`stage-*`, `values-*`, `document`).
2. `src/core/`: what all share. `files` (which files, by git), `git` (the only place that calls git), `languages` (list, endings and extractor number), with `libs/bloody-treesitter` for tree-sitter (grammars are packs loaded while running), `wire` (bytes), `rules` (loads the framework tables in `rules/`), `emit` (the only door into the graph), `packs`, `sorter`, `types`, `key`.
3. `src/languages/<name>/`: `extract` turns one file into rows of facts; `link*` finds what names and calls mean in this language. Java and Go write numbers directly (`link_nodes`).
4. `src/facts/`: runs the extraction over all files, keeps what did not change, saves the syntax trees that later steps need.
5. `src/link/`: the form that links are written in (`lean.facts`) and its reader.
6. `src/systems/`: `cdk/` runs AWS CDK code on values that may be unknown; `values/` is the value follower for HTTP needs and AWS calls to queues, topics, tables, buckets and functions. They read saved trees and never open source files again.
7. `src/store/`: `db` (SQLite), `db_graph` (writes graph.db; its `db_schema`, `db_ctx`, `db_digest`, `db_link`, `db_files`, `db_part`, `db_cross`, `db_plan` hold the parts by subject), `db_edit*` (edits it in place), `db_read*` and `mem_graph` (read it), `db_search*` and `search*` (search by words and meaning).
8. `src/questions/`: find, callers, callees, flow-from, cycles, modules, stages, groups of repositories.
9. `src/index/`: the order of the steps and what makes a step unnecessary. A step of `cross` is added in `src/index/systems.blood` and nowhere else: its name in `systems()`, its plan in `plan_of`, its run in `run_system`. `src/mcp/`: the MCP server. `src/c/`: small C parts for search.
10. `rules/<language>/*.json`: frameworks as tables. `examples/<name>/`: small projects with what must come out. `docs/formats.md`: every format, by section; read only the section you need.

## Commands
- Start every shell with `. tools/env.sh`. `$BLOOD check` (under a second) after each edit; `tools/build.sh` builds `./grafel` (about 4 s); `python3 tools/examples.py NAME` runs one example, without a name all (10 s).
- `$BLOOD show grafel.core...` and `grep -n` find things; names are written in full, like `grafel.wire.get_str`. The namespace stands at the top of each file and need not match its folder.
- `docs/blood.md`: what trips people up in Blood.
