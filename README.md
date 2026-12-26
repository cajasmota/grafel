# grafel, the next version

This branch is a new start: a smaller, faster grafel. The released version is on `main`.

## With grep

A companion to grep, not a replacement: grep finds text, grafel maps structure. Use grafel when the answer requires graph traversal: relationships, call chains, flows, impact. Reach for grep or Read when you need text search: a literal string, one known file, a config value. Pair them: grafel narrows the search space; grep verifies.

## Everyday use

- `grafel index [FOLDER]` indexes a repository (default: here) into `~/.grafel/repos/<name>-<hash>/`, or `GRAFEL_HOME` when set.
- `grafel callers NAME` asks from any folder inside the repository; `--in FOLDER` asks about another repository. A first argument that is an index folder with `graph.db` still works.
- `grafel list` shows every index with its path, size, age, and `gone` when its folder is missing.
- `grafel forget [FOLDER]` removes one index; `grafel clean` removes indexes whose folders or worktrees are gone.
- `grafel serve` starts the MCP server on the index of the folder it starts in.

- What is planned and how it is built: [docs/plan/backlog.md](docs/plan/backlog.md)
- State of the work: [docs/plan/backlog/](docs/plan/backlog/)
- Rules for agents: [AGENTS.md](AGENTS.md)
- The tool that hands out the work: `python3 tools/work/work.py`

It is written in [Blood](https://blood-lang.org).
