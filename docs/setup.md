# Setup

## Systems

macOS on Apple chips and Linux x86-64 are tested. Intel Macs work and are tested only under Rosetta, with no
promise; Intel processors from 2013 on (AVX2) are needed. `tools/build.sh --universal` makes one program and one
set of grammars for both kinds of Mac in `dist/macos-universal/`.

Windows x64 is built on a Mac or Linux with `tools/build-windows.sh`, which writes `dist/windows-x64/` when
`GRAFEL_WINSDK` and `GRAFEL_LLD` name a Windows SDK folder and an LLVM folder with `lld-link`. The program links
the C runtime dynamically, so a fresh Windows needs the Microsoft Visual C++ 2015–2022 Redistributable (x64)
for `VCRUNTIME140.dll`: https://learn.microsoft.com/en-us/cpp/windows/latest-supported-vc-redist

`python3 tools/check-windows.py` makes `dist/windows-check.zip` from `dist/windows-x64`: copy it to a Windows
machine, unpack it into one folder, put the embeddable Python 3 for Windows in `python/` there, and run `check.cmd`
with git on PATH. It runs all examples, `--edit` for all, three indexes of one folder while `callers` is asked in
a loop, one example with CRLF in every source, one in a path longer than 260 characters and one in a path with
spaces and `ü`. It prints one line for each and ends with `windows: N as expected, D differ, F failed`; failures
add the command, exit code, end of `index.log` and the first 20 differing lines. `--only-zip` makes the zip without
a Windows build for checking its layout on a Mac or Linux host.

On Windows the C helpers and Blood's standard library add the `\\?\` prefix to long paths. SQLite keeps its own
path limit, so `libs/bloody-sqlite/src/c/db_flat.c` gives it the prefixed path too. Renaming a finished file over an old one is tried
again for up to two seconds, because a virus scanner or another program can hold the old file for a moment.

At the end, `grafel check` prints `next: nothing to do` and exits 0. For that to be true:

- `grafel` is on PATH and its grammar packs for java, typescript, python, go and csharp are installed.
- The folder is a git repository and has an index (`~/.grafel/repos/...`, or `GRAFEL_HOME`).
- The MCP server is configured in the agent you use.

## Commands

```sh
grafel check                 # what is there and what to do next; exit 4 when something is to do
grafel grammars update csharp # install or update one missing grammar pack
grafel index                 # index this repository; repeat after source changes
grafel show NAME             # read the code of a thing and of what it calls
grafel serve                 # answer MCP on stdin/stdout for this folder
```

If several things are to do, run the command on the `next:` line and run `grafel check` again.
`grafel check --json` prints the same facts as one JSON object.

## Add the MCP server

Claude Code:

```sh
claude mcp add grafel -- grafel serve
```

opencode (`opencode.json`):

```json
{"mcp":{"grafel":{"type":"local","command":["grafel","serve"],"enabled":true}}}
```

Codex (`~/.codex/config.toml`):

```toml
mcp_servers.grafel = { command = "grafel", args = ["serve"] }
```

Cursor (`~/.cursor/mcp.json`):

```json
{"mcpServers":{"grafel":{"command":"grafel","args":["serve"]}}}
```

In each client config, one serve process belongs to the folder in the client config. After indexing another
folder, point the client config at it, reconnect or authenticate, then run a smoke `grafel find` for a known symbol. A background
`grafel serve` does not replace the client session: Not connected still means the client config or connection must
be fixed. Stopping or killing a serve process likewise needs a reconnect and the same smoke `find`.

## Local measures

Each index run and each question (command or MCP) adds one JSON line to `metrics.jsonl` in the index folder (`~/.grafel/repos/...` by default, or under `GRAFEL_HOME`). It records timings, memory, counts and unsupported file endings, and never code names or paths. Set `GRAFEL_METRICS=0` to leave the log unwritten. The file keeps its last 500 lines.

For a short summary of the measures of the repository of the current folder, in the terminal or over MCP as the `metrics` tool, run `grafel metrics`. It shows index times, peak memory and its step, files, languages, nodes, links, unknown calls, syntax errors and question runs by kind. With no index it says to run `grafel index`; with no measures log it says the log is off or missing and to run `grafel index` with `GRAFEL_METRICS` not 0, and it never reads another repository's log.

To give feedback, run `grafel report` (or `grafel report FILE`) and attach the file it writes (`grafel-report.md` in this folder by default). Read it first: it has the machine and program, a short table for each index named `repository 1`, `repository 2` in order of files with no repository names or paths, timings and peak memory, questions by kind, failed runs, the last 50 raw measure lines, and empty lines for `What did you ask?`, `What was wrong or missing?` and `What helped?`. Nothing is sent anywhere. If `metrics.jsonl` is missing or empty, run `grafel index` first; `GRAFEL_METRICS=0` switches the log off, so there is nothing to report.

## For AGENTS.md

Ask grafel instead of grep when the question is about relationships between code: who calls a
function, what it calls, what it reaches or depends on, which files import a module, what a request
or queue sets in motion, or where a named entity is defined. Use `grafel find NAME`,
`grafel callers NAME`, `grafel callees NAME`, `grafel flow NAME`, `grafel impact NAME`,
`grafel search WORDS`, `grafel show NAME` or the MCP tools. `search` answers with the best
places, how they connect, and the source of the best three functions with line numbers; `--code N`
sets the lines of source (default 120, 0 for the list alone). Use `grafel show NAME` instead of
opening files before you say what a function does or under which condition. Use grep for exact
text, literals, comments and configuration that the graph does not hold. `search` takes `--limit`
(default 20, highest 50), and `find` takes it too (default 20, highest 200). An unknown name answers with its
nearest matches and an unknown argument is ignored with a note on the last line, so a script continues. If grafel
says the index is not ready, run `grafel check` and follow its `next:` line.

grafel is a static graph of links found in source, not runtime proof. Zero static callers or a zero static schedule
count do not prove code is unused or a job is unscheduled; config or XML registration and reflection are not edges.
A sampled `show` body omits lines, so omitted lines are not the full body.
`flow` shows possible static calls, not control-flow branches or their order. Table read and write links exist only
where literal SQL is recognized; dynamic SQL, runtime-selected datasources and row-DTO `getTableName` patterns stay
unknown. Config or appconf and secret values, runtime cursor/rebuild procedures and live operations state are
not graph facts. For exact text, literals, config values, prose, documentation or hotspot ids, grep, Read or the
docs are the right tool; those are not graph facts. For one bounded symbol context, use `grafel pack NAME --lines N`
instead of a full `flow`; `N` caps the lines. For long arrays or sampled bodies, use
`grafel show NAME --from A --to B` or `grafel show NAME --grep TEXT`. For literal feature permission-to-role
grants, prefer `grafel roles PERMISSION`. Draw diagrams only when asked; diagrams are optional views, not a single
source of truth.
