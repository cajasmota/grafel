# What can become a library (`bloody-*`)

Looked at again at the end of every epic and milestone (docs/plan/backlog.md). Private repositories for now; publishing is the owner's decision.

A part qualifies when it knows nothing about grafel, somebody else would have a use for it, and its own tests can leave our complete check. Lines and dependencies: 2026-12-26, commit 108a44c38.

## Ready: they lean on nothing else in grafel
| Name | What | Now | Lines | Checked against |
|---|---|---|---|---|
| bloody-mcp | the MCP protocol for servers | src/mcp/protocol.blood | 383 | the MCP specification and its conformance tests |
| bloody-sqlite | SQLite without garbage for the memory manager | src/store/db.blood, src/c/db_flat.c | 306 + C | SQLite's documentation of its C interface |
| bloody-treesitter | tree-sitter grammars loaded at run time | src/core/syntax.blood, src/c/ts_flat.c | 337 + C | tree-sitter's own corpus tests |
| bloody-sorter | sorting more than fits in memory | src/core (grafel.sorter) | 249 | order and equality with a sort in memory |

## Likely: something has to be separated first
| Name | What | In the way | Checked against |
|---|---|---|---|
| bloody-gitfiles | which files belong to a repository: index, .gitignore, worktrees, without starting git | tied to our endings and test paths (src/core/files.blood, 813) | `git ls-files` on many repositories |
| bloody-yaml, bloody-xml | one tree for JSON, YAML and XML with lines | sits in src/systems/documents | the YAML test suite, the W3C XML tests |
| bloody-graph | a graph in SQLite: write, change, ask, rank | our kinds of nodes and links are in it (src/store/db_graph.blood, 2,443) | the results of NetworkX on small graphs |
| bloody-search | search by words over names and paths (BM25) | reads our tables (src/store/db_search.blood) | another BM25 on the same texts |
| bloody-openapi | addresses and operations of an OpenAPI document | writes our facts directly | the examples of the specification |

## Later, or perhaps never
| What | Why |
|---|---|
| Following values through code (src/systems/values, 7,000) | the most valuable part, but still changing every day |
| Reading CDK, CloudFormation, Liquibase | useful to others only together with our graph |
| The rule engine and the rules/ tables | the tables are the knowledge of grafel; others could add to them there |
| The backlog tool (tools/work) | Python, made for the way we work; perhaps a tool of its own |
