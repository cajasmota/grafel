# What can become a library (`bloody-*`)

Looked at again at the end of every epic and milestone (docs/plan/backlog.md). Each gets a public repository of the owner's personal account, with the MIT licence as grafel has it (owner, 2026-12-26). Before the first push: the private check on every file, no history of grafel, a README whose example was run from a fresh clone. No release and no version tag without the owner's word.

A part qualifies when it knows nothing about grafel, solves a whole task that somebody would look for a library for, and its own tests can leave our complete check. A helper does not qualify, however independent it is: it stays in src/core. Lines and dependencies: 2026-12-26, commit 108a44c38.

## Ready: they lean on nothing else in grafel
| Name | What | Now | Lines | Checked against |
|---|---|---|---|---|
| bloody-mcp | the MCP protocol for servers | libs/bloody-mcp/protocol.blood | 383 | the MCP specification and its conformance tests |
| bloody-sqlite | SQLite without garbage for the memory manager | libs/bloody-sqlite/db.blood, libs/bloody-sqlite/src/c/db_flat.c | 306 + C | SQLite's documentation of its C interface |
| bloody-treesitter | tree-sitter grammars loaded at run time | src/core/syntax.blood, src/c/ts_flat.c | 337 + C | tree-sitter's own corpus tests |
| bloody-sorter | sorting more than fits in memory | src/core (grafel.sorter) | 249 | order and equality with a sort in memory |

## Likely: something has to be separated first
| Name | What | In the way | Checked against |
|---|---|---|---|
| bloody-graph | a graph in SQLite: write, change, ask, rank | our kinds of nodes and links are in it (src/store/write/db_graph.blood, 2,443) | the results of NetworkX on small graphs |
| bloody-search | search by words over names and paths (BM25) | reads our tables (src/store/search/db_search.blood) | another BM25 on the same texts |
| bloody-openapi | addresses and operations of an OpenAPI document | writes our facts directly | the examples of the specification |

## Later, or perhaps never
| What | Why |
|---|---|
| Following values through code (src/systems/values, 7,000) | the most valuable part, but still changing every day |
| Reading CDK, CloudFormation, Liquibase | useful to others only together with our graph |
| The rule engine and the rules/ tables | the tables are the knowledge of grafel; others could add to them there |
| The backlog tool (tools/work) | Python, made for the way we work; perhaps a tool of its own |
| Listing the files of a repository; reading YAML and XML | helpers, not libraries (owner, 2026-12-26) |
