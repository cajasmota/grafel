# Formats

| Section | What it is for |
|---|---|
| syntax.facts | fact rows extracted from each source file |
| Expressions | expression encoding inside facts |
| Go | Go-specific fact details |
| The calls tree (`Z` row) | statements and expressions saved for CDK and AWS calls |
| syntax.index | reuse index over syntax.facts |
| syntax.text | signatures, comments and function body words for search |
| TypeScript grammars by ending | which grammar pack each ending uses |
| Go resolver | Go names and interface calls |
| entities.facts | entity rows of the old form, kept by `cross` (CDK and needs) |
| links.facts | link rows of the old form, kept by `cross` (CDK and needs) |
| Graph files (all little-endian unless noted) | the twelve built graph files |
| Git, one module (`src/core/git.blood`) | how the indexer asks git |
| The list of files (`src/core/files.blood`) | which files a run sees |
| Run record (`run.record`, `index.lock`): when a folder's results still belong to their inputs | when a folder's results still hold |
| Several languages (`grafel index <root> <dir>`) | steps and records of one multi-language index |
| CDK (`grafel.cdk`, run by `cross`) | AWS CDK reading and its entities and links |
| Value follower (`grafel.values`, run by `cross` after CDK) | following HTTP need and AWS call addresses |
| Graph facts (Java only) | lean.facts records and numbering |
| Graph facts of several languages | parts, cross facts, and CDK/needs conversion |
| Units of `cross` | the separate CDK, needs, documents and join processes |
| graph.db (`grafel index <root> <dir>`) | the SQLite graph, its schema, edit and search tables |
| Readers beside one writer, and runs killed | reading and writing one file safely |
| Questions from graph.db | who answers each question and in what order |
| Same bytes, and what an edit runs | publishing, records, search and algorithms |

Numbers inside records are **uvarint**: 7 bits per byte, low bits first. A **string** is a uvarint length, then bytes. A **frame** is a 4-byte little-endian length, then a record. `grafel.wire` implements all of these.

## What an edit changed (`graph.changed`)
Written by `stage-db-edit` beside `graph.db`, for the steps after it; a graph.db that is written whole leaves none. Text, sorted, each line once. First `edit<TAB><id>`: the sha256 of the `graph.db.record` that the edit started from. Then:

| Line | Meaning |
|---|---|
| `file`, `+file`, `-file` and a path | the file's facts differ (a comment is enough), it is new, or it is gone |
| `node <id> <kind> <path>` | a node came, went, or has another owner, name, form or extra |
| `line <id> <kind> <path>` | a node has another line or length only |
| `link <src> <dst> <kind>` | a link came or went |
| `linkline <src> <dst> <kind>` | a link has another line, count or reason |
| `fact <id> <key>` | a fact beside a node or one of its links differs |

The rows of changed files are compared before and after, with the links at both ends, and so are the nodes that belong to no file. The rows of `cross` are not in it: they are written again at each run.

## The files read anew (`files.changed`)

`<dir>/files.changed` lists the sources that stage-facts read anew since the finished graph.db. Its first line is `from <id>`,
the id of that graph.db (`grafel.facts.db_record_id`). Then one line per source: `+file <lang> <path>` for a new source,
`file <lang> <path>` for one whose content changed, and `-file <lang> <path>` for one the old index had and this run does not
list. A run that stops keeps its lines when the list starts from the same graph.db; another graph's list is written anew.
graph.db written whole removes it, with the `facts.before` of each language it names.

`<lang>/facts.before` holds the old frames of the changed files, for the linker (T780): frames as in `syntax.facts`, one after
another, each with a 4-byte little-endian length before it. The first string of a frame is its path. A frame that the old facts
cannot give (damaged, or not there) is not written. A list that goes on keeps the frame of a path it has already.

A file that was not read, of a language that the `names` line does not hold, concerns no step whatever its `rows` (a step that reads
TypeScript trees only says `names typescript`; a record without the line is `names *`). A file that was not read, whose `rows` digest differs, concerns no step when its old frame (from `facts.before`, and only when
`files.changed` starts from the graph of `graph.changed`) and its new frame have the same rows P, T, I and E in order and content,
and each name of the C and N rows of the new frame is a name of a C or N row of the old one (kind and name). A call that went is
then not a reason to run; a call that came, or any other import, is.

The search (`stage-db-search`) reads the list only when it starts from the graph it searches. It decides the listed files
(one lookup by path each), the files with no row of their own path in `searched`, the files of the nodes that `graph.changed`
names, and the files of the handler nodes that `handlers_apply` renamed or restored: a mount in another file can give a
handler another name or take it away. It drops the rows of the gone files (a row of `searched` with no file). Every other
file is kept without being named.
Group 0 (the nodes without a file, `cross` included) is written again only when `graph.changed` is missing, names a node with no
path or a node from 1000000000 on, or the digest of `cross/lean.facts` is not the one kept in meta `search.rest`.
Any other list (missing, damaged, from another graph) makes the search compare every file, as before. `search_stale` is stale
exactly when the list starts from this graph and has lines.

## Steps (`src/steps/`)
A step reads the graph and some files, and writes entities and links that no single language can know: CDK, following values, documents. `src/index/systems.blood` is the only place that names them: `systems()` lists them in the order they run, `plan_of` judges each one, `run_system` runs it. `src/steps/` knows no technology: a step begins with `grafel.steps.begin(plan)`, which keeps the last result or says why it runs (`<step>: run: <why>` in `index.log`), and ends with `grafel.steps.end(running, seen)`.

Every step writes into `cross/<step>/`: `entities.facts`, `links.facts`, `inputs` (what it read, as `<sha256><TAB><path>`), `open.txt`, `said.txt`, files of its own, and `unit.record`. The join reads the first four of each step, in the order of their names.

**`stage-steps <root> <dir> <cdk|-> <lang>...`** judges every step of `systems()` in order, before any step runs: as `begin` does (its inputs held, else what it looked at touched), with one `Edit` (`src/steps/edit.blood`) for all of them, so `graph.changed`, `files.changed`, the marks and the frames of the changed files are read once. A kept step is finished there. The names of the due ones, one a line, go to `<dir>/steps.due`; `grafel index` then runs `stage-step` for each, in order, and removes the file. A step whose inputs include a file below `cross/<earlier>/`, where that earlier step is due, is due without a judgement, and so is `needs` when its table of inputs is stale. The next run writes `steps.due` anew before it reads it.

**`seen`: what a step looked at.** A step that can say it gives it to `end`; one that cannot runs whenever an input differs. `seen.graph` holds the id of the finished graph.db that the result belongs to; it is written last, when an index ends. The next run keeps the result when `graph.changed` starts from that graph and touches none of this:

| Line | The step runs again when |
|---|---|
| `input <sha256> <path>` | an input that is no facts of a language differs. The sha256 is the input's digest as the step began (taken with the snapshot of `begin`, never read again); an input that was not there then has no line |
| `read <rows> <whole> <moved> <path>` | the file's facts differ, but for the size of its source; with `lines false`, only `moved` counts |
| `asked <id>` | a call of this function came, went or moved, or this type has another child |
| `type <name>` | a type of this name that a group looked up (by name, even when no file has it) came, went or got another name in an unread Java or Go file (see `t` below) |
| `called <name>` | a called name that a group looked up came in an unread file (see `C` and `N` below) |
| `followed <id>` | this function, or a call in it, changed |
| `root <path>` | a function in this file or folder came or went |
| `wanted <identity>` | a function with this identity is there now |
| `kind <n>`, `fact <key>` | a node of this kind, or a fact of this name, changed |
| `names <languages>` | a file of one of these languages that the step did not read has other imports, exports, types, package or called names (`names *`: every language; `names` with nothing after it: none). `lang=KINDS` names only some rows of that language: `P`, `T`, `I`, `E` (in order), `e` (the E rows that pass on a module, and whether there is any E row), `C` and `N` (a name that came; the step's `called <name>` lines hold the called names it looked up, and a step without any keeps the old rule), `t` the T rows that only one frame has, by name, and the N rows too when `N` is not in the list (Go), each name that is looked up gives `type <name>`; `f`, `v`, `m` and `b` the F, V, M and B rows (in order, without places; a place is a line or offset, digits of a value stay, and B is by the function around it and its count in that function), each changed row concerns the step only when its name, or its owner (the type around F and M, the function around V and B), is in the step's `called <name>` lines; a plain language is every kind |

A changed file that no `read` line names is judged by its old and new frame, from `<lang>/facts.before` and `syntax.facts`. This is done only when `files.changed` starts from the graph of `seen.graph`; otherwise, or when a file has no old frame, the step runs. A file of a language that `names` does not name concerns nothing. Its frames are compared by their `rows` digest: the same digest concerns nothing; else its imports, exports, types, package or called names decide, as `names` says (calls and creations that went concern nothing). A record that holds a `file` line has another form, and the step runs.

A `called` line in the record is a name the step looked up; an older record without any `called` line runs every group once. The values step looks up through `ix_has_callname`, and at scan selection it looks up the call names the rules give in every file; it also records the names of fields, variables, exports and members it follows, so all of them are in the record. A new C or N name in an unread file concerns the step only when it is in `called`; it then gives the key `called <name>`, of the groups that looked it up (else the whole step). A changed F, V, M or B row of an unread file concerns the step only when its name, or for V and B the M row around it, is in `called`, with the same key. The N rows hold object creation types; their readers are the values step through the callname table and CDK's survey, which does not record called names, so for CDK N stays as before.

`lines` says whether the result holds absolute lines (`lines true`, the default; CDK and documents). `moved` is `whole` without its places
(line and offset numbers, also the place of a function that some languages write between its flags and its parameters, ` 167 string`, and the line steps of a calls tree), so a comment above a function moves none of it. A step that
holds no absolute line says `lines false`, and then only `moved` decides for a read file, and a `linkline` row never does.
`placed <path>` names the files that hold an absolute line of the result (the endpoints and handlers of `needs`); they count
whole even with `lines false`. A link a step writes holds its line relative to its source: `line - source line + 1073741824`
(`src/link/rel.blood`), and the line itself when the source has no line.

`begin` says what an edit concerns (`Running.concern`): `why` is the first reason, or "" when none; `all` is true when the whole
step must run (no record, another graph, an input or another form of the record, a read
file's other imports, names or types, a new file, an unknown line); else `keys` are the table keys above that changed, each once.
A caller keeps its own notes per key and recomputes only what has a key it did not note. Nothing concerned means "", false, no keys.

It also runs again for a new or a gone file, and whenever one of the files is missing.

**`docs`** gives `kind 7` (its endpoints are read whole), and every file that a handler was looked up in, found or not, as `read` lines. A change in such a file runs it, except a comment at its end, so a handler that moves gets its new line. A Go handler gives a root: the folder of its `main`. A TypeScript handler gives each of its four endings; a Java handler gives every file named like its class.

## syntax.facts
**A query that only lists kinds** (every pattern `(kind) @name`, one named node, each kind once: Go and Blood) is not run as a query: the walk that flattens the tree notes the listed nodes, which gives the same captures in the same order (`node_list` in `src/ts_flat.c`). Any other query goes to tree-sitter. The names stay in `query.scm`.

One frame per source file, in `git ls-files` order: the path as a string, then rows. A row is one byte `k`; uvarints `s`, `e`, `l`, `el`; strings `a`, `b`, `c`. `s`/`e` are byte offsets and `l`/`el` line numbers counted from 1, unless noted.

| k | Fact | a | b | c |
|---|---|---|---|---|
| `P` | package (Java, Go) | name | | |
| `I` | import | Java: path; others: local name | Java: `static` or empty; others: module | others: imported name, `*` for the whole module |
| `E` | export or star import | name or `*` | module | source name |
| `T` | type | name | kind | TypeScript: alias text; Go: type text of an alias or a type |
| `X` `Y` | extends, implements | type text | | |
| `G` | type parameter; `s`/`e` are those of its owner | name | bound | |
| `M` | function | name | return type text | Java: parameter types joined by `;`; TypeScript, Python: flags, a space, start of the function, and for TypeScript a space and parameter types joined by byte 0x1f; Go: flags, a space, start, a space, parameter types joined by `;` |
| `F` | field | name | type text | expression of its value |
| `V` `W` | local variable, for-each variable (Java); `s`..`e` is where it is visible | name | type text | expression; Java: `@` for a constructor parameter |
| `H` | lambda parameter without a type (Java) | name | expression of the call receiving the lambda | parameter number |
| `R` | returned value | start of the function | expression | |
| `B` | loop (Go, Java, TypeScript, C#, Python); `l`..`el` are its first and last lines | | | |
| `C` | call; `s` is where the called name starts | name | expression | |
| `N` | object creation | type text | | Java: arguments, each an expression with its length before it |
| `A` | annotation; `s`/`e` are those of the thing it is on; an annotation nested in another annotation's arguments is a row of the same declaration | short name | pairs: argument name, expression |
| `J` | augmented assignment (Python) | target text | operator | expression |
| `Q` | raw source text of a field's value (Python) | field name | source text of the value | |
| `K` | class keyword (Python); metadata of a declaration (TypeScript) | keyword name, or metadata kind | expression of its value, or name | |

The extractor of each language decides every detail. Python writes `J` rows by walking the tree after its query captures.
Python writes `Q` rows for the fields assigned at module or class level, so rule tables can read a setting as written.
TypeScript writes `K` metadata rows with `a` the kind (`alias`, `cjs`, `export_value`, `handler`, `lazy`, `member`, `static`, `value`), `b` the name and `c` the expression or value. A function with parameters also gets `param_calls` when a call in it hands on one of them, `b` the hash of those calls.

Java writes an `A` row named `$sql` for the string pieces of a method body, read only by its SQL text builder, and an `A` row named `$android_layout` for each `R.layout.<name>` in a method body, with arguments `name` and, when it is an argument of `setContentView` or `inflate`, `sets`.

The linker reads a frame with `src/link/world_frame.blood`: `said` gives the words of the names, signatures, calls, types and functions, and `outside` a digest of the rows the other files can see (no `s`, `e`, `l`, `el`; no `C`, `N`, `V`, `W`, `H`, `B`, `Z`, `J`, `Q`). The literal text of a call's first argument, when it starts with a capital letter and has no blank, is one of its names. A frame that does not read is hashed as bytes.

## The small world (`src/link/world_pick.blood`)
An edit of a class annotation relinks the whole language, because `A` rows are in `outside`; a named query call in another file then sees the new text. `pick` says which files the linker of Java or C# must see for some changed files. It reads graph.db and `<lang>/syntax.index` (read only) and no linker runs. Its input is the `Said` of the old and the new frame of each changed file.
- It starts with the changed files, and with the files whose stem is `Ways.always` (the caller's; "" for none).
- A changed file is read by all its names, any other by its signature. Each name gives the types of that name (node kind 3). With `Ways.by_package` a type is taken only when its package is the file's own or an import names it (`pkg.*`, or `pkg.` and a part of it is the name); otherwise every type is taken. Their files join the world and are read in turn.
- Then the files that extend or implement a type of the world (links of kind 3 and 4, `seq` below 1,000,000), read by their signatures.
- At last, for each name the changed files call, the two files with the smallest `source` that have a function (kind 4) of that name.
- With `Ways.by_import` (Python and TypeScript) the names of a changed file still give the types of that name; a file's other neighbours are its import links in graph.db (kind 2): all of a changed file's; of another file only those that declare a word of its signature (kind 3 or 4 with that name) or pass names on (an `E` row with a module; any `I` row of a Python file; an `__init__.py` also names its submodules without an import). The file a passed module names belongs to the world too, along the chain, until a file already in the world ends a circle. The module is resolved by the language's own resolver, the same as the full link; when it cannot be used, the whole language is linked with the reason in index.log. Named passes are followed only for names the changed files use and the original names of passes already followed; a `*` pass, or any pass when the file is reached through a wildcard import or export, is followed for all its modules. More than 100 passes whose names are not known give up with a reason. The types a file declares are the types of the world, so the files that extend them still come next. The package step is left out.
- A changed file that names a module its old frame did not name (an `I` or `E` row) gives up with `a new import`: graph.db does not know yet where it leads.
- The result is in the order of syntax.facts. It gives up with a `why` for a new file, for a world over 500 files, and for a frame that does not read.
- `file.frame` is a hash, so the place of a frame is always taken from syntax.index.
- A language whose `<lang>/syntax.facts` is under `Ways.from_bytes` is linked whole, not in a world (`GRAFEL_WORLD_FROM`, when a number, replaces `from_bytes`; the examples set it to 0 so they test the world).

**The world folder (`grafel.world.world_make`).** `<dir>/world/<lang>/syntax.facts` holds the frames of the chosen files in syntax.facts order, each with its length before it; `src.path` is copied, and `<lang>/syntax.extra` (TypeScript's CDK files) when it is there, `files.record` and `files.run` of `<dir>` go to `<dir>/world/`, so a linker that reads the folder above finds them. Nothing else is copied.

**Text of a world (`grafel.world.world_said`).** For the nodes of some paths, one sorted line each, with no node numbers. A node: `path|kind|form|shown name|which|line|length`, where `which` counts the nodes with the same path, kind, form and shown name, by line then length. A link under its node: `link kind|target|line|bound`, its target being the target's node text without line and length, or the name of an outside target. A field: `field name type line`. A fact beside: `fact key value`; its subject is a node, or a link when its top bit is set (the link's place among the L records). Records: S a string, N a node, L a link, F a field, P a fact beside; R (rule numbers) and X (cross records) are not needed and are skipped. `world_rest` gives the same texts for everything else (other files, nodes without a file, and their lines, fields, facts and links); an edit of one file must leave it as it was, else it is linked whole.

**`grafel stage-world <lang> <dir> <path>...`** (hidden, `src/index/hidden.blood`) prints one line per path: `same <files> <path>` when the world's links are the known ones, `other <files> <path>` with up to five lines `- known` or `+ world` after it, or `none <reason> <path>` (not in the index, a new file, more than 500 files, or the linker failed). `<files>` is the number of files in the world. The folder `<dir>/world` is removed at the end.

**Putting a world into `lean.facts`** (`grafel.world.world_put`, `src/link/world_put.blood`). `world_put(old, world, paths)` takes a language's `lean.facts` and the one of its small world, and returns the `lean.facts` with the world's links for the nodes of `paths`, or nothing when they do not fit. The records of `old` keep their order and numbers. The nodes of `paths` keep their numbers and take the world's line and length; their links, fields and facts beside are left out. The world's links whose source is one of them follow at the end, with their facts beside, and so do the world's fields of them. A fact beside a node follows that node, as the writer puts it: a node fact is written right after its node. A link's target is the number of the same node in `old`: a node of `paths` by its position, any other by its text (path, kind, form, shown name), which must fit exactly one node. A rule of the world (bound 16 to 239) is found in `old` by its text, else it is added as an R record before its first use. Nothing else is compared: a node of kind 6 to 9 that no link reaches any more gives nothing. `grafel stage-world` checks it: with the links the same, `world_put` of the world, and `world_said` of the result for every file, must equal `world_said` of `lean.facts`; else it prints `other put <path>`.

## Expressions
One tag byte, then strings. `grafel.wire.op` writes them, `grafel.wire.parts` reads them. `?` alone means "not worth describing".

| Tag | Parts | Meaning | Languages |
|---|---|---|---|
| `v` | name | a name | all |
| `t` `s` | | this/self, super | all |
| `f` | object, field | member access | all |
| `c` | receiver or empty, name, arguments... | call | all |
| `C` | receiver or empty, name, positional arguments..., keyword name, value..., number of positional arguments | call with keyword arguments (Python) | Python |
| `k` | type text, (Java) value text | a value of this type (TypeScript keeps `true` and `false` as that text, read as `boolean`); a Java class literal has type `Class` and the class name as written | Java, TypeScript, Go |
| `A` | value, type text | a cast: the written type, except that `any`, `unknown`, or the same library type with only `any`, `unknown` or `never` as arguments keeps the value and its type | TypeScript |
| `&` | value | address of it (Go) | Go |
| `*` | value | the value it points to (Go) | Go |
| `S` | text | a string | all |
| `T` | | a text, its value unknown | Python |
| `+` | left, right | addition | all |
| `[` | items... | list | all |
| `a` | value | an element of it | all |
| `L` | body start, body expression, then (TypeScript, Python) async, return type, function start | lambda | all |
| `r` | object, object text, method | method reference | Java |
| `w` | value | awaited | TypeScript, Python |
| `|` | left, right | either one | TypeScript, Python |
| `g` | type text, call | call with a type argument; Go: the type arguments, then the call or the value they apply to | TypeScript, Go |
| `o` | key, value, ..., line | object literal (last part after the pairs, 9 digits) | TypeScript |
| `x` | tag call, line, attribute count, key, value, ..., children list | JSX element (line is 9 digits), only where a route can stand | TypeScript |
| `h` | call, parameter number, argument number, keys... | parameter of a callback | TypeScript |
| `i` | value, number | that item of a tuple | TypeScript, Python, Go |
| `b` | value, index text | subscript | Python |
| `u` `d` `m` `n` | items...; key, value, ...; start and body; type | tuple; dict; comprehension; caught exception | Python |
| `q` | value | `?` on a fallible value: the value itself | Blood |

Python writes `True`, `False` and `None` as `v` with those words.

## Go
Go is read from its own grammar (`grammars/go`). Decisions the facts above do not settle:
- `I`: `a` is the local name as written (empty, `.` or `_`), `b` the path without quotes, `c` empty.
- `T`: `b` is `struct`, `interface`, `alias` or `type`; `c` is the type text for an alias or a type, empty otherwise. Only top-level declarations have rows. A type declared inside a function has no row, and neither have its fields or methods.
- `G`: a type parameter, bound to its constraint. A method's receiver type arguments (`List[T]`) are `G` rows with an empty bound, owned by the method.
- `F`: one row per struct field name. An embedded type has `c` `@embedded`, `a` its own name and `b` its text with any `*`. A named struct field has in `c` its tag as written (`gorm:"..."`), empty when it has none. An interface method has `b` `func` and its signature, and `c` `@method`. An embedded interface element has `c` `@embedded` (`a` empty for a union). A package-level `var` or `const` has its type and its expression. `c` is never an expression when it starts with `@`.
- `K`: a package-level `const`, with its name in `a`; it tells a call's constant string from a package `var`.
- `M`: `a` is `Receiver.Name` for a method (the base type, without `*` or type arguments). `b` is the result types joined by `;`. Flags in `c` are `generic` and `pointer`, joined by `,` and possibly empty. A bodyless declaration has a row too.
- `D`: a type declared inside a function: `a` its name, `b` its type text; `s`..`e` is where it is visible.
- `L`: a function literal with results: `s` is the start of its body, `b` the result types joined by `;`.
- Type texts (all rows) have no comments or strings (struct tags), and a line break inside braces that ends a field or method is written `;`.
- `l` of a `V` or `W` row is a byte offset: the name means this variable only from there on (the end of the declaration, or of the ranged expression). 0 for parameters and type switch variables.
- A type switch `V` of a clause without exactly one type has the switched value in `c`.
- A call whose callee is indexed by a name, `F[T](x)` or `fs[i](x)`, has as receiver `g` of the index text and the operand; type arguments taken off a callee (`F[*T](x)`) wrap the whole call in `g`.
- `V`: receiver, parameters and named results (visible through the function or literal), `var`, `const` and `:=` locals (visible to the end of the enclosing scope, `NONE` if none), and the variable of a type switch in each clause. `_` is never a variable. `b` is the type text when it is written, `[]T` for a variadic parameter inside the function, empty otherwise.
- `W`: `range` variables declared with `:=`. The key is `?`. With two names the value is `a` of the ranged expression. For a name whose `c` is `?`, `b` is the ranged expression.
- `R`: `a` is the start of the nearest function declaration or literal.
- `C`: `a` is the name called, empty when the callee is a value (`fs[0]()`). `c` is `go` or `defer` for the call of such a statement, and `generic` for `F[T](x)`, which the grammar reads as a conversion to `F[T]`; its expression is `g` of the type arguments and the call.
- `N`: a composite literal `T{...}` and `new(T)`. `c` is a `[` list of the names and members (`v`, `f`) that the literal holds, those of nested literals without a type included; empty when there are none. A nested literal with a type has its own row.
- Several names from one expression are items of it: `v, ok := m[k]` gives `i` of `a(m)` at 0 and 1. Receives and assertions take the same rule.
- Predeclared type names are identifiers in this grammar, so `F[int]` is an instantiation while `m[k]` with a variable `k` is an element.
- `new(T)` is `k` `*T`; `make(T, ...)` is `k` `T`; `T{...}`, `[]byte(s)` and `x.(T)` are `k` of their type; `-x`, `+x` and `^x` are `x`; comparisons and `&&`, `||` and `!` are `k` `bool`; other arithmetic is `?`. Literals: `int` and `iota` are `k int`, floats `float64`, runes `rune`, `true` and `false` `bool`; `nil` is `?`.
- A call of a builtin is a `c` like any other. `T(x)` where `T` is a type cannot be told from a call by the grammar: it is a `c`.
- `X`: a name that an `init` function assigns (`a` the name, `s` where it is written). Only `init` functions are read, from their own trees. The linker gives such a package `var` no start value.
- Callbacks through a package `var`: a name handed over that no function of its package has (`lambda.Start(Handler)`) is that `var`, and its start value gives the functions. A name or member is followed as for a function value; a call `F(x)` gives `F` and each argument, by the same rules; a library call gives its arguments only. Each `var` followed is one step, and the chain stops at 4 (a `var` that names itself). A local of the same name hides the `var`.
- A call's argument `q.NAME`, with `q` an import of a package of the project, has the start value of `NAME` in that package, found by the import path (`internal`). A `var` counts when no `init` of its package assigns it; an assignment in another function is not seen. A local `q` hides the import.

## The calls tree (`Z` row)

The value follower needs statements, conditions, assignments, literals with their fields, named arguments and line numbers that the rows above do not hold (expressions there write `?` for much of it). The facts stage, which has the parse tree already, writes them as **one extra row per file**, the last row of the frame. Every reader of today looks for its own row kinds only and passes this one by; `grafel rows` (the dump that is compared with the reference) leaves it out. Languages: Java, TypeScript, Python, Go (not Blood). The gates in `rules/needs/http.json` join the SDK calls' gates (`rules/calls/aws.json`): a repository that names one gets the trees too, and both files are the rules the program mark covers. The queue library names from `rules/needs/queues.json` are in the gates of `rules/needs/http.json` as well, so their files get trees and the facts stage needs no second table path.

| Field | Content |
|---|---|
| `k` | `Z` |
| `s` | number of nodes written in `b` |
| `e` | number of bytes of the source file. Read for the source budget of the calls (`MAX_SOURCE`) only; a kept run does not compare it, since a comment changes it and moves no answer |
| `l`, `el` | 0 |
| `a` | the names: uvarint count, then that many strings, each different, none empty, in the order first used by a node (for a node the name, then the aux) |
| `b` | the nodes in preorder |
| `c` | empty |

**A node** is one byte `h`, then what `h` says:
- `h & 31`: the kind (below); 32: a name follows (uvarint, 1-based into `a`); 64: an aux follows (same); 128: a child count follows.
- After the name and aux (each only if flagged): uvarint zigzag(line - line of the previous node written; before the first node, 0), so 0 is the same line, 1 is -1, 2 is +1. Then the child count, if flagged; the children follow at once.
- A byte `0` as a child is "no receiver" of a bare call: nothing follows it.

The first node is the file itself (kind 1, no name, line 1; its children are the tree below).

**Kinds:** 1 file, 2 import, 3 class, 4 field, 5 function, 6 parameter, 7 variable, 8 assignment, 9 call, 10 keyword argument, 11 `new`, 12 object literal, 13 pair, 14 text, 15 name, 16 member, 17 index, 18 concatenation, 19 either-of, 20 list, 21 return, 22 annotation, 23 other.

**Lowering.** From the tree-sitter tree, by node kind of the grammar; the *line* is that node's line unless said; `lower(x)` is this function applied to a child, and a child that lowers to nothing is left out. *Named children* are the named nodes, comments left out. *text(x)* is the source bytes of x as UTF-8 (lossy). *unquote* drops everything before the first quote (`"`, `'`, `` ` ``) and that quote from both ends (three of them for a triple quote). *bare* drops leading `*&[]`, then cuts at the first `<`, `[`, space, `{` or `|`. *tail* is what follows the last `.`.

| Grammar node | Node |
|---|---|
| `comment` | nothing |
| `identifier`, `property_identifier`, `field_identifier`, `type_identifier`, `package_identifier`, `shorthand_property_identifier(_pattern)`, `this`, `self`, `super` | name(text) |
| string literals (`interpreted_string_literal`, `raw_string_literal`, `string_literal`, `string`, `template_string`) | without a `template_substitution`/`interpolation` child: text(unquote); else concatenation of, in order, the first named child of each substitution (lowered) and each `string_fragment`/`string_content` as text |
| `selector_expression`, `member_expression`, `attribute`, `field_access` | member(text of field `field`/`property`/`attribute`), child lower(field `operand`/`object`) |
| `method_reference` with two named children | member(text of the second, aux `ref`), child lower(first) |
| `method_invocation` | call(text of `name`, line of `name`), children: lower(`object`) or "no receiver", then lower of each named child of `arguments` |
| `call_expression`, `call` | if `function` is a selector/member/attribute: call(name of its field, its line), receiver lower(its `operand`/`object`); if an identifier: call(its text), no receiver; else call(""), receiver lower(function). Then the arguments; a `generator_expression` as arguments is one argument |
| `new_expression`, `object_creation_expression` | new(bare(text of `constructor`/`type`)), children: the named children of `arguments` |
| `composite_literal` | object(bare(text of `type`)), children: the named children of `body` |
| `if_statement` | other(aux `if ` + text of `condition`, or `if a condition` when over 60 bytes), children: the named children |
| `keyed_element` | nothing if under two named children; else pair(unquote(text of the first)), children: lower(second), then lower(first) |
| `object`, `dictionary` | object(""), one child per named child: a `pair` whose key is a `computed_property_name`, or a dictionary key that is not a `string`: pair("", aux `computed`) with lower(value) and lower(the key, or the inside of the computed name); else pair(unquote(text(key)), line of the pair) with lower(value); `shorthand_property_identifier`: pair(text) with a name(text); anything else lowered |
| `array`, `list`, `tuple` | list of the named children |
| `spread_element` | other(aux `spread`), child lower(the expression) |
| `literal_value`, `literal_element`, `parenthesized_expression`, `non_null_expression`, `as_expression`, `await_expression`, `await`, `expression_list`, `unary_expression`, `expression_statement`, `satisfies_expression`, `cast_expression` | nothing if no named child; a cast: lower(last); `literal_value` or `expression_list` with more than one: list of them; else lower(first) |
| `binary_expression`, `binary_operator`, `boolean_operator` | children lower(`left`), lower(`right`); concatenation for `+`, either-of for `\|\|`, `??`, `or`, else other |
| `ternary_expression`, `conditional_expression` | nothing if under three named children; either-of (conditional: first and third; ternary: second and third); the ternary's either-of has as name the text of its `condition` with each run of spaces, tabs and line breaks made one space (none at the ends) |
| `subscript_expression`, `index_expression`, `subscript` | index, children lower(`object`/`operand`/`value`), lower(`index`/`subscript`) |
| functions (`arrow_function`, `func_literal`, `lambda_expression`, `lambda`, `function_expression`, `function_declaration`, `method_declaration`, `method_definition`, `constructor_declaration`, `function_definition`, `generator_function_declaration`) | function(name, "" for the anonymous ones; aux: the Go receiver type, bare). Children, in order: the receiver as a parameter (name, aux its type); the parameters; the body; the annotations. A parameter: an identifier is parameter(text); an `assignment_pattern` (`method = "POST"`) is parameter(text of `left`), child lower(`right`); an `object_pattern` or `array_pattern` (`{ url, data = {} }`) is parameter(text of the pattern); else parameter(each `name` field, else `pattern`, else the first named child; aux bare(`type`, a leading `:` dropped)), children: lower(`value`), annotations, and other(aux `stored`) if it has an `accessibility_modifier` or starts with `readonly `. The body: a `block`/`statement_block`/`constructor_body` is other(aux `body`) with its named children; anything else is other(`body`) holding return(lower(body)) |
| classes (`class_declaration`, `class_definition`, `enum_declaration`, `interface_declaration`, `record_declaration`) | class(name, aux `record` for a record). Children: for a record the parameters as field(name, bare type; children: annotations); then the body's named children; then the annotations |
| `type_spec` | only a `struct_type`: class(name), one field per `name` (aux bare type), whose child is text(unquote(tag), aux `tag`) when there is a tag; else nothing |
| `field_declaration`, `public_field_definition` | field(name of `declarator` or of itself, aux bare type), children: lower(its `value`), annotations |
| `variable_declarator`, `const_spec`, `var_spec` | variable(name, aux bare `type`, else the parent's), child lower(`value`) |
| `short_var_declaration`, `assignment_statement`, `assignment_expression`, `assignment` | the left side is the first of an `expression_list`/`pattern_list`. An identifier in a `short_var_declaration` or (python) `assignment`: variable(name, aux bare `type`) with lower(`right`); else assignment with lower(left), lower(right) |
| `return_statement` | return of the named children |
| `keyword_argument` | keyword(name) with lower(`value`) |
| `import_spec` | import(local name: `name`, else the last path element (the one before a `/vN` end); aux the path) |
| `import_statement`, `import_from_statement`, `import_declaration` | other with one import(local, aux module) per name: TypeScript default, namespace and named imports (alias else name), a bare one with name ""; Java `import_declaration` import(tail, aux module) unless its first child is an `import_spec(_list)`, which lowers each; Python each `name` (alias else name; module `module_name`, else the name) |
| anything else | other of the named children; `decorated_definition` with one child is that child; a `block`, `statement_list` or `statement_block` with under two children is its only child (or nothing) |

**Annotations** (Java): the `annotation` and `marker_annotation` of the `modifiers` child: annotation(tail of `name`) with one pair per argument: an `element_value_pair` is pair(key) with lower(value), anything else pair(`value`).

**Left out** (nothing reads them): a child of an *other* node with empty aux that is a name, text or other node with no aux and no children; this is applied from the leaves up, so an *other* that loses all its children goes too.

**The full syntax.** The tree above is what the value follower needs, the *plain view*. It leaves out what the CDK reader needs: statements and their order, blocks, conditions, loops, operators, patterns, flags, imports and exports. The full form is the **same tree in the same stream**: a node may have a **prefix** that says how it looks in full, and nodes that the plain view does not have are written among the others and marked. A language writes the parts it can; today TypeScript writes prefixes, in repositories where CDK can run (a tracked `*.ts` file names `aws-cdk`). Java, Python and Go write none, and their rows are what they were.

**The prefix** is the byte `0x1F` (kind 31 is never a node), then a byte `m`, then what `m` says, then the node as above (`h`, name, aux, line, count, children):
- `m & 3`: the plain view. 0: the node is in it. 1: **hidden**, it and all below it are not. 2: **spliced**, the node is not, its children take its place (in the parent, which is also their parent).
- `m & 4`: a byte follows, the **syntax kind** `x` (below).
- `m & 8`: a uvarint follows, 1-based into `a`: the **syntax text**.
- `m & 16`: a byte follows, the **flags**: 1 static, 2 arrow function, 4 getter, 8 setter, 16 parameter that is also a field, 32 optional.
- `m & 32`: a uvarint follows: zigzag(syntax line - line of this node). Without it the syntax line is the node's line.

The order of what follows `m` is that of the bits: kind, text, flags, line. "no receiver" (`h` 0) never has a prefix. The line delta of a node is still against the node written before it, hidden ones included. `s` of the row counts the **nodes of the plain view only**, so a reader of the plain view sizes its arrays as before. **A reader of the plain view** reads every node (for the line), and builds its tree by two rules: a hidden node is skipped with its subtree, a spliced node is replaced by its children. It gets the tree of the rules above, byte for byte when written again. The names of `a` are in the order first used by any node written (name, aux, syntax text).

**Syntax kinds** (`x`); children are the full-view children in order. Where a kind has a text, it is the syntax text, else the node's name:

| x | Kind | Children; text |
|---|---|---|
| 1 | block | statements |
| 2 | variable declaration, one per name | pattern, value? |
| 3 | expression statement | expression |
| 4 | if | condition, block, block? (else) |
| 5 6 | for of, for in | pattern, expression, block |
| 7 | for | block (initializer), condition (a `true` when none), step (19 when none), block |
| 8 102 | while, do while | 8: condition, block; 102: block, condition |
| 9 | return | expression? |
| 10 11 | switch; case | 10: value, case...; 11: value (none for `default`), block |
| 12 | throw | read nothing below |
| 13 | try | block, block? (finally) |
| 14 | function declaration; text: its name | function |
| 15 | class | base (19 when none), member...; name is the node's name |
| 16 | enum; text: name | member (45)... |
| 17 18 | break, continue | read nothing below |
| 19 | nothing (an empty part) | |
| 30 | number; text: as written | |
| 31 | text; text: the string itself, taken as it is. A text node **without** syntax kind is read from its name with the escapes: `\n`, `\t`, else the character after `\` | |
| 32 | template | pieces (texts) and expressions |
| 33 34 35 | boolean (text: `true`, `false`), null, undefined | |
| 36 | name; text: the name | |
| 41 | call | only without syntax kind (below) |
| 45 | property `name: value`; text: the name (else the node's name) | value |
| 46 | computed property `[k]: v` | key, value |
| 47 | spread | expression |
| 48 | function | parameter (66)..., block; flag 2 arrow |
| 49 50 51 54 | unary, binary, assignment, update; text: the operator (`=` for a plain assignment) | operands |
| 52 | ternary | condition, then, else |
| 53 | not followed (opaque) | read nothing below |
| 60 | pattern: a name; text: it | |
| 61 62 | pattern of an object, of a list | 61: 63 or 65...; 62: patterns, 70 |
| 63 | entry of an object pattern; text: the key | pattern |
| 64 | pattern with a default | pattern, expression |
| 65 | rest pattern | pattern |
| 66 | parameter | pattern, default?; flag 16 |
| 68 | class field; text none (the node's name) | value?; flag 1 |
| 69 | method; text: its name | function; flags 1, 4, 8 |
| 70 | hole in a list pattern | |
| 100 | **through**: not a node of the syntax, its children take its place | |
| 101 | **skipped**: not in the syntax, with all below it | |
| 103 104 | a name the file imports, exports; text: the local name, for an export the exported name | two 105 nodes: module written (import) or local name (export); then the imported name (`*`, `default`) or the module re-exported from (empty when none) |
| 105 | part of 103 or 104; text: it | |

**A node without syntax kind** is read from its plain kind: name: 37 `this`, 38 `super`, 35 `undefined`, else 36; text: 31; member: property of the value (kind 39), children the object, line the syntax line; call: as written `name(receiver)`: the called expression is the member `name` of the receiver, or the name alone when the receiver is "no receiver", or the first child when the name is empty, then the arguments, and the call's line is that of the called expression; `new`: kind 42, every child, the first being the class (hidden); object literal: 44; pair: 45, or with aux `computed` 46 (written value, key); list: 43; index: 40; file: 1. Any other plain kind has a syntax kind.

The statements of the file are the children of the file node; after them come its 103 and 104 nodes, hidden. A function's parameters are its children with syntax kind 66; its body is the child with syntax kind 1.

**Files git does not list** that CDK needs (a start file under an ignored `bin/`, what it imports there, and what the classes of an app whose start file is missing import) are written by the facts stage of TypeScript to `syntax.extra`, frames as in `syntax.facts` with only the `Z` row, one per file, and listed in `extra.inputs` with everything else the discovery looked at (a sha256, or `-` for a file that was not there, a tab, the path). Both are beside `syntax.facts`, so no other stage sees these files. A repository without CDK has neither.

## syntax.index
Our own file, so the reference does not have it.
- **Head (format 2):** `GPIX`; uvarint format number; uvarint `EXTRACTOR`; 32-byte sha256 of the language name and, for Blood, the package name (not the pack: each file has its own); uvarint length of `syntax.facts`.
- **Per file:** path as a string; 32-byte sha256 of its content; uvarint offset and length of its frame (length includes the 4-byte prefix); one byte, 1 if the file has syntax errors; 32-byte sha256 of the frame; 32-byte key of the grammar pack the frame was read with (`grammar_key`: the pack's `grammar.json`, `query.scm` and library, the language and, for Blood, the package name). A frame is reused only if its content and this key match.
- **End:** 32-byte sha256 of everything before it.

`grafel facts <lang>` also writes `src.path` beside the facts: the root as it was given. `grafel resolve <lang>` reads the repository's input files from the table through it, every run, so they are no part of the reuse key.

## syntax.marks
Our own file, written by `stage-facts` beside `syntax.index` in each language folder (after it). It holds the three digests
of each file that the steps compare (`mark_of`, `src/steps/marks.blood`), so that they are not made again from the frames.
- **Head:** `GPMK`; one byte, `MARK_FORM`, raised with every change of how the digests are made; 32-byte sha256 of the whole `syntax.index` as it is written.
- **Per file**, in the order of `syntax.facts`: path as a string; 32-byte frame hash (as `syntax.index` has it); then
  `rows`, `whole` and `moved`, 16 bytes each (the first 16 bytes of each digest).
- **End:** the sealed form of `grafel.files` (`seal`): 32-byte sha256 of everything before it.
- **Use:** `marks` reads it when it is sealed and its index hash is the sha256 of the `syntax.index` now in the folder;
  otherwise (missing, damaged, or of another index, for example after a stop before it is written) the frames are read.
- **Writing:** a file whose frame hash is in the old `syntax.marks` keeps its digests; the others are read and hashed. More
  than 200 of them are split in three tasks, each reading its share in order with its own piece buffer. An up to date
  run writes nothing. Not in the list of outputs of the stage: a folder without it works as before.

## syntax.text
Our own file, written by `stage-facts` beside `syntax.index`. It holds, for
each file of `syntax.facts`, the signature, the comment and the body words that search takes for the declarations of the
file, so that `stage-db-search` does not open the sources again. A folder that has none (an index from before) is parsed
again in full.
- **Head:** `GPTX`; uvarint `TEXT_FORMAT` (3).
- **Frames:** for each file of `syntax.facts`, in its order, one frame with no prefix: uvarint count of distinct strings, the
  strings (each a string: uvarint length, bytes; string 0 is the empty one, so an empty comment costs one byte); then uvarint
  count of lines and, for each line in increasing order, uvarint line (from 1), uvarint index of its signature, uvarint index
  of its comment, uvarint index of its body words. Two lines with the same text share the string.
  The lines are those of the file's rows of kinds `T`, `M`, `O` (types, methods, functions), always; and `C`, `N` (calls and
  `new` expressions) and `F` (fields and variables) only in a file that names a calls gate or `aws-cdk` (`wide_names`,
  `Shared.gates`): only such a file has a calls or CDK node (`decl_lines`, `src/facts/text.blood`). The signature and the comment
  are `signature` and `comment` of `src/store/search.blood` on the file's bytes, with the Python rules for a `.py` file.
  A signature starts where the declaration begins: empty lines and annotations above it are skipped, an annotation runs
  to its closed round brackets, brackets in strings and comments do not count, an annotation still open after 60 lines
  falls back to skipping lines that begin with `@`, and a declaration on the same line as its annotation follows it.
  The body words are for a function with a body (`M` row, not in test code): the words of its lines 2 to 120, as `split_into`
  writes them, each stemmed word once and kept as written for `take` to stem; one-letter words, numbers, the key words of the
  languages, and the words of its name, path, signature and comment are left out. They are separated by spaces. Made only for a
  file that is parsed now.
- **Trailer:** for each file in the same order: the path (a string), 32-byte sha256 of its content, uvarint offset and length
  of its frame, and 32-byte sha256 of the frame.
- **End:** u64 little-endian offset of the trailer, and nothing else. No hash is taken over the trailer or the file: a file
  whose header or trailer does not parse has no places, and its files are parsed again.
- **Reuse:** a file whose content and grammar key match `syntax.index` takes its old text frame from the old file, copied in
  windows of at least 1 MiB (the frames that follow each other cost one read). The old frame of `syntax.facts` is checked
  against its own hash when it is read, as before, so a damaged facts frame is parsed again. A text frame is not checked when
  it is copied: `stage-db-search` checks it when it reads it (below), and a frame that is not as written is read from the
  source instead. A file with no old text in the trailer, or another content, is parsed again. The index keeps its own hash
  (checked when it is read).
- **Use:** `stage-db-search` takes a node's signature, comment and body words from the frame of its file when the frame's
  content is the content in `syntax.index` and the frame's hash is right. Only a line that is not in the frame (a node whose
  line no row starts, for example a CDK construct inside a method body) makes it read the source, once for the file; that read
  is counted (`GRAFEL_OPENS`, below). The words of a node are the same either way, except that a node read from the source
  has no body words.
- **`GRAFEL_OPENS=<file>`** (measuring only): every place that opens a source appends a line `<step> <path>` to that file:
  `facts` (the first pass reads a file), `gate` (the calls and CDK gates read a file to see whether a library is named),
  `lines` (a file of a list is hashed again), `db-search-fallback:no-line` and `db-search-fallback:no-text` (search reads
  a source). Nothing reads that file.

## TypeScript grammars by ending
One language, `typescript`, with several grammars. A file's ending picks its pack (`grafel.syntax.grammar_of`): `.ts` → `typescript`; `.tsx` → `tsx`; `.js`, `.mjs`, `.cjs`, `.jsx` → `javascript`; `.vue` takes the grammar its script blocks name. Every pack is in `grammars/built/<name>/<version>` with the same three files as the others, and `tools/build-grammars.sh` builds it. `.d.ts` is left out, and so are `*.min.js` files and any file with a line of more than 5,000 UTF-8 characters: each is named on stderr as `grafel: left out <path>: <why>` and never parsed.

- **Packs in one run:** `typescript` is always needed; `tsx` and `javascript` only when a listed file has that ending or is a `.vue` file (its grammar is in its script). A pack that is not installed is an error only for the files that need it; a pack that cannot be loaded is an error of the run.
- **Vue single-file components (`.vue`):** the TypeScript parser gets the file's text at the same length, with each byte outside the top-level `<script>` blocks a blank and line ends kept, so byte places and lines are those of the file. Both `<script>` and `<script setup>` stay in it. A `<script>` tag inside `<template>`, `<style>`, another block or a comment is no block; `</script>` inside a string ends the block there, as in Vue. `lang="tsx"` or `lang="jsx"` takes the `tsx` grammar, `lang="ts"` the `typescript` grammar, and no `lang` the `javascript` grammar. Every `.vue` file gets a component node named by its file stem (`OrderCard` for `OrderCard.vue`), a function node as a React component is, exported as its default: top-level code of the script belongs to the component, and `import OrderCard from './OrderCard.vue'` resolves to it. A file with no script has only the component.
- **Run record (`run.record`):** for TypeScript, the run's identity also covers each of the other two packs that is installed beside the `typescript` pack, so adding or changing one of them runs the stage again.
- **JSX uses (tsx and javascript only):** an element `<X …/>` or `<X>` with a capital name, or `<ui.Table/>` with a member name, is a `C` row (a call) of the component, like `X()`: a call row with the component name, and as its expression the call `c` with an empty receiver (or the object of a member) and the name. Its `c` field holds the element expression `x` only when the element has an attribute in braces whose value is an element, a name or a text, or has a direct child element of its own tag, and its parent element has not the same tag; that `x` holds its attributes with a text, a name or an element as value, and as children only the elements of its own tag, in the same way. As a value of an object key, JSX is `x` with tag and child elements only and no attributes, at most 4 levels deep and 16 elements in all. Elsewhere (returned values, lambda bodies, arguments and array items) JSX is `?`. The `CALLS` link is the kind a call uses: a component is called when it renders (React calls the function, or creates the class), so `CALLS` fits better than `CREATES`, which is for `new`. A lower-case name (`<div>`, `<ul>`) is HTML: no row.
- **Function values:** a plain name, or a member of a namespace (`api.getClients`, or a declared namespace), that resolves to a project function or a project class that extends `React.Component`, and is given as a call argument, an object value (including `{ save }` or `{ home: HomeScreen }`) or a JSX attribute gets `MAY_CALL` from the function or module around it, bound 2, at the line of its place. Functions include a `const` arrow, `memo(...)` and `forwardRef(...)`; a type, an interface, a class that is no React component, an all-capitals constant and a library function or component get none. A parameter or local of that name shadows it as for a call. A capital name gets the link only when the function around it has no `CALLS` or `ROUTES_TO` link to it already, and the same name twice on one line gives one link; a route component (`path` with `element`/`component`/`Component`, or a component given to `createElement`) already has the route's `ROUTES_TO` link. The facts do not grow: the arguments and objects stand in the expression of the call or value row, the attributes in the `x` of the `C` row.
- **CommonJS (javascript only):** `const x = require("m")` gives an `I` row with the name `*` (a namespace), as `import * as x`; `const { a, b: c } = require("m")` gives one named `I` row each (only plain names: a nested pattern is not read). `module.exports = { a, b: c }` gives an `E` row for each shorthand name and for each pair whose value is an identifier; `exports.x = …` and `module.exports.x = …` give an `E` row for `x`. A `require(…)` call makes no `C` row. A declaration that destructures a `require` has no local `V` row (its names are imports); a declaration `const u = require("m")` is a value as any other. A function expression or arrow assigned to `exports.x` or `module.exports.x` is a named function of the file. A function expression or arrow given in place as the last argument of a method call on a plain name with a string literal first argument, or as the last element of such an array argument, is set aside as a candidate handler; the linker keeps it only when the file imports a module of `rules/needs/offers.json` and the method is one of its route methods. The value follower keeps such a node only when an endpoint was made for it, named after the whole address `handler of <VERB> <path>`; a candidate without an endpoint is removed, and all other function expressions and arrows get no node and keep their calls in the function or file around them. A name bound by `const { a } = require("m")` is a member of `m`: a call `a()` links to `ext:<m>.<a>`; a namespace that is called itself (`express()`) links to `ext:<m>`.
- **Calls through a computed callee (javascript only):** `handlers[key]()` gives a `C` row whose receiver is `?`, so the resolver leaves it as an unresolved link named by its text. Nothing is guessed by name.
- **Imports across endings:** `module_file` tries `a.ts`, `a.tsx`, `a.vue`, `a.js`, `a.jsx`, then `a/index` with those endings, then the path as it is. A specifier with a JavaScript ending (`./a.js`) is first stripped of it, so it finds `a.ts` as well as `a.js`.
- **Not understood:** prototypes, `module.exports = <identifier or function>`, computed exports, `import()`, nested `require` patterns, `require(<non-literal>)`, and `require(…).prop`.

## Go resolver
- The name of a function is its package's import path (nearest `go.mod` above the file, plus the folder) `.` its name, `Type.method` for a method; an outside test package ends in `_test`. Without a `go.mod` the path is the folder.
- An import is followed into the repository only within the same module; anything else is `ext:`.
- `MAY_CALL`: from the caller of an interface method to the methods of the module's types whose method set holds the whole interface with the same signatures.
- **Function values:** a function or method of the module named as a call argument, a composite literal field or a list element gets `MAY_CALL` from the function around it (from its file at package level), bound 2, at the line of the call or literal. The callee of a call is not named, and a call handed to another call is read by its own row; a function called at once gets only its `CALLS`. A conversion's argument (`http.HandlerFunc(serve)`) is a call argument. A parameter or local of that name hides the package's function; a local whose initializer is a function value gives that function. A member resolves to a method value (`s.serve`) or a package function of the module (`util.Handler`); a library name gives nothing. The facts do not grow: the arguments stand in the expression of the call, the fields and elements in that of the literal, whose leaf names are `v` and `f`. The same function named twice in one call gives one link.

A file is reused only if all of this matches. A new program, or a change in `rules/`, gives another `program` mark, which clears the index folder and reads everything again (see "Run record"). `EXTRACTOR` is something else: it says which grammar packs fit this program.

## entities.facts
The old form, kept by `cross` for CDK and the needs. One frame per entity: strings kind, name, file, qname, sub, `""`, language, `""`; uvarints line, end; then properties: a uvarint count, and key and value strings sorted by key. The sub `file` makes only the node of the file, for links that a step gives to a file no language reads (a template).

## links.facts
The old form, kept by `cross` for CDK and the needs. One frame per link: 16 bytes source identity, 16 bytes target identity (zeros if none), strings kind and text, then properties. The properties are always `bound` (the reason) and `line`. Text is empty for a project target, `ext:...` for a library, `?name` when unknown. A `RUNS` link from CDK or CloudFormation also has `target_file`, the path of the target's file; `graph.db` does not get it, and the value follower uses it to look up the target without reading every function.

Identity: `h128([kind, name, file, qname])`.

## Graph files (removed)
An earlier version wrote `entities.dat`, `entities.off`, `names.idx`, `links.dat`, `external.dat`, `out.off`, `out.to`, `out.kind`, `in.off`, `in.from`, `kinds.dat`, `rank.dat`, `names.sfx` and `graph.stamp` beside `graph.db`. Nothing writes or reads them now: `graph.db` holds the graph. `grafel index` removes these names from a folder (`grafel.facts.old_graph_files`).



## Git, one module (`src/core/git.blood`)

Every call to git of the indexer goes through `grafel.git.run`. A repository is not trusted: git's answers are read, no program a repository or the user names is run for us, and no setting or environment variable of the user changes what is read. The environment of a call is `PATH`, `HOME`, `LC_ALL=C` and `GIT_OPTIONAL_LOCKS=0`; the settings below come first on the command line, `-c` outranks every file.

| Setting or thing | Commands | What it could change | What we do |
|---|---|---|---|
| `core.quotePath` | `ls-files`, `check-attr` | quoted names | `false`: names are raw (also `-z`) |
| `core.checkStat=minimal` | `diff-files` | a changed file reported as unchanged | `default` |
| `core.trustctime` | `diff-files` | a change of content not seen | `true` |
| `core.ignoreStat` | `diff-files` | stat assumed unchanged | `false` |
| `core.fsmonitor` (a program) | `ls-files -v`, `diff-files` | a program of the repository says what changed; it is run | `false`: it is not run |
| `core.untrackedCache` | `ls-files`, `diff-files` | stale cache | `false` |
| `core.preloadIndex` | `diff-files` | speed only | `true` |
| `core.fileMode` | `diff-files` | a mode change flagged as content | `false`: only content counts |
| `core.symlinks` | `ls-files`, `diff-files` | a link read as a file | `true`: a link has mode 120000 and is never vouched for |
| `submodule.recurse` | `ls-files`, `diff-files` | submodules read into the listing | `false` |
| `diff.relative`, `diff.ignoreSubmodules` | `diff-files` | the names printed | `false`, `none` |
| `filter.<name>.clean`, `.smudge`, `.process` | `diff-files` (compares contents) | a program runs on each file that has the filter | a file with a `filter` attribute is left out of `diff-files` by an exclude pathspec (`:(exclude,literal)`), and is never vouched for: it is opened |
| `core.autocrlf`, `core.eol`, `text` | `diff-files`, `ls-files` | the bytes on disk differ from the blob | not pinned: the size rule of the run record covers them (a line-ending change changes the size) |
| `core.attributesFile`, `info/attributes`, `.gitattributes` | `check-attr` | which files have a filter, ident or working-tree-encoding | honoured: `check-attr` reads them; a file with one of these attributes is not vouched for |
| `diff.external`, `diff.textconv` | none (no patch is printed) | nothing | not run by these commands |
| `core.hooksPath`, hooks | none of these commands runs a hook | nothing | not run |
| `core.excludesFile` | `check-ignore` | the user's own ignore file would hide folders | `/dev/null`; `ls-files` is only given `--exclude-per-directory=.gitignore` |
| `.git/info/exclude` | `check-ignore` | a folder reported as ignored | a match from any file that is not a `.gitignore` of the repository does not count |
| `alias.<name>` | any | a command replaced | git runs the built-in command; no alias is used |
| `grep.*` | none (`git grep` is not run) | nothing | not used |
| `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`, `GIT_OBJECT_DIRECTORY`, `GIT_CONFIG*`, ... | any | the repository read is another one | not passed on: the environment is the one above |
| `safe.directory` | any | git refuses the repository | not overridden: git's refusal is reported as it is |

The commands:

| When | Calls |
|---|---|
| every run | `ls-files -z` (the tracked files; the list of the run is made from it, see the next section) |
| only for names not seen before | `ls-files -o -z --exclude-per-directory=.gitignore [-- :(literal)<name>...]` (up to 200 names on the command line, more: all of them); `check-ignore --no-index -z -v -n --stdin` for new folders |
| only when it pays | `ls-files -z --format=%(objectmode)%x09%(objectname)%x09%(objectsize)%x09%(stage)%x09%(path) -- *.java ...` (ids and blob sizes; needs git 2.38), `ls-files -v -z -- ...` (a tag other than `H`: not vouched for), `check-attr -z --stdin filter ident working-tree-encoding`, `diff-files --name-only -z --relative -- *.java ... :(exclude,literal)<filter files>` |

So an unchanged run and an ordinary edit make one call, and a run in a new worktree makes five. It pays when the record was made in another folder, when 50 or more sources of all languages have another stamp than recorded, or in a folder without any record. A call that fails says what git wrote: `grafel: git ls-files in <root>: fatal: not a git repository ...`.

**What git says is checked by what we can see.** A source is taken as unchanged without being opened only when: when it was recorded, the length of the bytes read was the blob's size (`objectsize`), so git had changed nothing on checkout; and now, git's id is the recorded one, git does not list the file as changed, its size on the disk is again the blob's, it has the `H` tag, and it has no `filter`, `ident` or `working-tree-encoding` attribute. No list of settings has to be complete: a setting that changes the bytes changes the size. No rule turns trust off for the whole repository. A file changed since git was asked is not vouched for. A run that takes files over from another folder prints one line, for all languages together: `worktree: N files taken from <the --from folder>, M opened (K changed, F with a filter, S of another size)`; no line when nothing was taken over (a first index, an edit, an unchanged run). N are the sources git vouched for; M the others; K, F and S count among M the changed ones, those with a filter (a filter's files are left out of `diff-files`, so a changed filter file is counted under F), and those whose length on disk is not the blob's.

**Limits.** More than about 2000 filter files (the exclude pathspecs are on the command line) are not excluded: then git's view is not used and the files are opened; one line says so. This is a count of files, not a setting.

## The list of files (`src/core/files.blood`)

**What is listed:** what `git ls-files -c -o --exclude-per-directory=.gitignore` would say: the tracked files (a removed one too, until git is told), and the files git does not track yet unless a `.gitignore` of the repository names them. The user's own ignore file and `.git/info/exclude` are not read. A repository inside (a folder with `.git`, or a submodule) is not looked into; a symbolic link to a folder is a file, not followed. A folder that cannot be read is named (`grafel: cannot read the folder X: ...`) at every run and the run goes on. The output folder, when it lies inside the root, is left out. From this one list come the languages (by their endings, TypeScript without `.d.ts`), the sources of each, the input files of the table `rules/inputs.json` and `cdk.json`, at every run; nothing else lists files.

**Without walking by git:** `ls-files -o` reads every folder, so it is not asked for that. `<dir>/files.record` keeps the stamp of every folder that is not ignored (empty ones and ones with only ignored files too: a new file there changes no other folder), and the digest of every `.gitignore` (and of those above the root, up to the folder with `.git`). A run stats the folders and reads only those whose stamp moved, or was less than 2 s old when taken (up to three at a time when there are 64 or more). A name it does not know is asked about: a folder with `check-ignore` (a match counts only when it comes from a `.gitignore`), a file with `ls-files -o`. What was left out is remembered, so it is asked once. A name git no longer tracks is judged like a new one. A changed, new or removed `.gitignore`, or another root, judges everything again. When nothing differs, nothing is written.

**`files.record`:** `GPFL1`; root (string); uvarint time (ns) the stamps were taken; git's `ls-files -z` output as it was (string); the listed files git does not track (uvarint count, strings); the names left out (the same); the `.gitignore` files (count; name, 32-byte sha256, zeros without one); the folders (count; name, kind byte: 0 read, 1 ignored, 2 a repository of its own, 3 not readable; stamp, five uvarints); sha256 of all before it. A damaged one is as none. It is not copied by `--from`.

**`files.run`** (the list of one run, for its stages; written when a stage is about to start, removed at the end of the run; the stages get it with `--files <path>`, and one started by hand asks git itself): `GPRN1`; the names (count, strings); uvarint time the run began; byte: git was asked; byte: its answers are usable; uvarint time it was asked; the vouched sources (count; name, 32-byte fingerprint, blob size as text); the changed names; the names with a filter (count, strings each); sha256.

**`<dir>/<lang>/gates.calls.record`, `gates.cdk.record`:** the sources read that named no SDK library (or `aws-cdk`), so that only new and changed ones are read again, in place of `git grep`: `GPGT1`; sha256 of the gate names; count; per file: name, stamp, byte "the stamp was too fresh", sha256 of the content; sha256. A file is passed over when its stamp is the recorded one, or git vouches that it holds what the run record says it held and that digest is the recorded one. `--from` copies them.

**Code we do not read:** a run in which a step ran prints one line, `not supported: 212 .rs, 14 .kt` (the endings that `rules/endings.json` does not map to a language and that no language reads; that file maps each ending to its language and is read by `src/core/files_ending.blood`; the most files first).

**`--times`** adds, for the main process: `time step <stage> with its process: S s` for each step, `time main list of files`, `stamps and records`, `git ids`, `graph checks and records`, `other (locks, packs)`, and `time all: W s, main M s, steps S s`.

## Run record (`run.record`, `index.lock`): when a folder's results still belong to their inputs
Our own file, written by `grafel index` (both forms) in each output folder, last, after facts, resolve and build have finished. The next `grafel index` reads it first: when it holds, nothing runs and the answer is `up to date: nothing changed`. `grafel facts`, `grafel resolve` and `grafel build` do not write it; a stale record is harmless, since the outputs it names are checked too.

**Contents:** `GPRUN`; 32-byte identity (what made the outputs: the language, grammar and options, not the root); 32-byte root hash (sha256 of the root as given) and 32-byte common hash (sha256 of git's common folder, zeros without git): together, where it was; uvarint T, the wall-clock time in ns at which the stamps of the inputs were taken (`before`; 0 with no input); uvarint count; one entry per input and output, in order: kind byte (1 source, 2 input file of `rules/inputs.json`, 3 output), name, present byte, stamp (five uvarints: size, modification time in ns, status-change time in ns, inode, device), 32-byte digest (zeros when none), 32-byte git fingerprint (sha256 of the text "<mode> <blob id>" of a source that git vouches for when the stamps are taken and that is not listed as changed; zeros otherwise and for the other kinds); last, the sha256 of everything before it.

**Identity** (sha256): language name, `INDEX_FORMAT`, `EXTRACTOR`, the grammar key (for TypeScript, of every pack beside it, see the section above), and the options (`no calls`, `lean`). Any change of one of these means the stages run. A change of the program or the rules is not in the identity: the `program` mark clears the whole index folder first.

**`program` mark.** At the start of `grafel index`, under the index lock, the program's own file and every file of `rules/` (path and content, sorted by path) are hashed into the text in `<dir>/program`. The folder the program lies in is not part of it, so the same program in another folder has the same mark. When `program` is missing or differs and the folder holds an index, everything kept there is removed except `index.log`, the locks, the root mark and the new `program`, and `index.log` gets the line `new program: everything is read again`; the run then goes on as for a new index. The mark is written before the first step, so a stopped run is not taken for one of another program. Questions refresh the index through the same function. An index asked with `--as-is` is read as it is and is not cleared.

**TypeScript with CDK.** The record ends, before its hash, with the sha256 of `extra.inputs` (zeros without one), and every line of that list must still hold: a start file git does not list that changes, appears or goes runs the facts stage again.

**What is recorded:**
- Sources: the files of the language in the list of the run, in order. Stamp: taken before the facts stage reads anything (at the time T above). Digest: the content sha256 the facts stage read, from `syntax.index`.
- Input files of the language from `rules/inputs.json`: its names (a `*` in a name matches any text) and endings, matched against the list of the repository, not under `node_modules` or `vendor`, and not when the language has no source in the repository. Stamp and digest taken before the run. They are inputs of `resolve` and of `needs`. A file over 1 MB is only hashed.
- Outputs: `syntax.facts`, `syntax.index`, `syntax.text`, `lean.facts` in the lean form, the twelve graph files, and `src.path`. Stamp after the run; `syntax.facts` also has its digest. A folder of one language of several has no graph files, and its record names none.

**Stamps first, git only when asked.** `grafel index` takes the stamp of every source once, for all languages, before anything else. Git is asked for the ids (see "Git, one module") only when 50 or more of them have another stamp, when the record's place is another root, or when no language has a record; once for the run. A record's id is taken from the record for a file whose stamp holds, and is set only after a full pass. Git's id of a source is recorded only when the length on disk was the blob's size (`objectsize`), so git had changed nothing on checkout. The git view is not withheld for any setting or attribute name: a filter, ident or working-tree-encoding attribute on a file leaves that file out (it is opened), and a clean filter is never run by us (`diff-files` leaves those files out). The common folder of a record is read from the `.git` files (device and inode), not by asking git.

**Where a record may be believed.** `placed`: 0 the same root (up to date by stamps, as before; a frame by stamp or by git's id); 1 another root with the same git common folder (never up to date; a frame by git's id only, and no stamp of that other folder is compared); 2 anything else (nothing is taken from the record). `facts_tests` pins "another root is never the same run" for up to date.

**When it is compared:** identity equal; the same source list, input file list and output list. A source or input file whose stamp is the recorded one is taken as unchanged; otherwise git decides when it can: the file's fingerprint now is the recorded one, `git diff-files` does not list it, and its length on disk is the blob's size; otherwise its content digest decides, so a file changed and changed back is unchanged. What git does not vouch for, and is therefore read as before: a link (mode 120000), a submodule, a conflict, a file with a flag other than `H` in `git ls-files -v` (assume-unchanged, skip-worktree), any `.gitattributes` listed as changed, and every source when git fails. An output must have its recorded stamp; a `syntax.facts` with another stamp is accepted when its content digest is the recorded one. Anything else, a missing record included, is not up to date. Only the stages that are needed then run; `syntax.index` still reuses each unchanged file's facts.

**Reuse by the record (`stage-facts`).** Before it lists or reads a source, `stage-facts` reads the record of its folder once, and trusts it only when all of these hold: it has the identity of this run's plan (the same `identity` as above); its hash is right; and its `syntax.facts` and `syntax.index` still have the stamps it recorded, so it belongs to them. A missing, damaged or foreign record, or one whose outputs moved, is as if there were none. With a trusted record, a source is not opened when all of these hold: it is in the record as present; its stamp now is the recorded one, or git vouches for it as above; neither its status-change time nor its modification time is at or after T minus 2 s (a file changed within the clock's granularity of T is read, as git does with its index); and the old `syntax.index` has the same content digest and grammar key for it. Its frame is then copied from the old `syntax.facts` and checked against the frame hash in `syntax.index`. Everything else is read as before. A source that a rule leaves out has no old frame, so it is never taken from the old facts; it goes through the same test as before. `stage-facts` does not write the record: the stage that finishes the run (`index`) does, after its outputs.

**The fingerprint is written only when it can be trusted:** `before` writes it for a source that git vouches for when the run begins, and `record` writes it only when that source's stamp is the one `before` took (a source that changed during the run gets zeros, so the next run reads it).

**`grafel index <root> <dir> --from <other>`.** When `<dir>` has no `run.record` and `<other>` has one of the same `program` mark, the files of `<other>` are copied into `<dir>` under the lock of `<other>` (`copy_file`: a clone where the file system has one). Not copied: locks, temporary files, `*.part`, `files.run`, `program`, `index.log`, the top-level `run.record` and the other records (`*.record` but `gates.*.record`: the list's, the graph's, the units', the resolvers'; those steps run), the `.seen` cache beside each list, and the outputs that name paths: `inputs`, `extra.inputs`, `src.path`, `open.txt`, `said.txt`, `join.said`, `resolve.said`, `stage.said`, `*.said`. Each language folder's `run.record` is copied and taken over (`take_over`): its place stays the other root's (so the first run there trusts frames by git's id only); an output whose size and modification time are the copy's keeps the copy's stamp, any other output keeps its old stamp, which does not hold, so its step runs; the record gets a new hash. The facts stage then reads a file only when git does not vouch for it.

**When it is written:** only if every source, input file and output can be named. Before naming, the outputs that the facts stage and resolve wrote are synced (the graph files were synced by the build). The record goes out as `run.record.tmp`, synced, then the folder is synced, then the record is renamed. Otherwise no record is written, and the next run does everything.

**Sync and power cuts:** every sync here is `SyncMode.Ordered` (macOS `F_BARRIERFSYNC`, Linux `fdatasync`): it keeps what was written before ahead of what is written after, and does not wait for the drive's cache. So a power cut can lose the newest results, which are made again, but cannot leave a graph name over unwritten bytes (data before rename) or a record over outputs that are not there (outputs and their renames before the record's rename). This rests on the file system and drive honouring the barrier; it has not been tested with a power cut.

**What a reader does:** `grafel index` believes outputs only through the record. `grafel find`, `callers`, `callees` and `serve` do not read the record: they open the graph files and check that their sizes agree.

**Left by a killed run:** `grafel index` removes, right after taking the lock, its own temporary files (`*.tmp` of the stages, `inputs.seen.tmp`, `extra.inputs.seen.tmp`, `ent.run<n>`, `link.run<n>`, `ext.run<n>`, and the `.blood-tmp-` files of earlier versions), also in `<dir>/cross` and its folders. Other files stay.

**Lock:** `index.lock` in the output folder holds an exclusive advisory lock (`flock`) for the whole `grafel index`. A second run on the folder waits for the release, for at most 60 s, and says `grafel: another run is writing <dir>; waiting for it to finish (at most 60 s)`; then it looks again at what changed, and usually finds nothing to do. `--no-wait` keeps the old answer: it fails at once with `another run is writing <dir>`. Blood 0.0.22 has a blocking lock but no time limit for it, so the wait asks again every 50 ms. The system drops the lock when the process ends, so a killed run never leaves one behind.

**Limits:** a stamp is trusted without reading the content, so a file that keeps its size, times, inode and device is taken as unchanged. The status-change time is set by the system, so a replacement with other content shows a new stamp unless the clock was set back. Outputs other than `syntax.facts` are compared by stamp only: a copied folder runs again. The program and the rules are hashed into `program`, so a change of them clears the index folder and reads everything again; the files themselves carry no version of the code.

## Several languages (`grafel index <root> <dir>`)
The run ends when the graph can answer everything: facts and linking per language, `cross`, building, `grafel analyze`, `grafel search-index` (words always, meaning when `GRAFEL_VECTORS` names a pack). A `<root>` that is a language name is the usage error for a forgotten folder; a folder named like a language is written `./java`.
- **Options:** `--langs java,go` indexes only these. `--no-calls` leaves out the calls to AWS: no calls trees in the facts and no AWS links from the value follower (CDK and HTTP needs stay); it is part of each language's and the graph's record. `--one-process` runs every step in one process. `--times` ends each step with `time <step>: S s, cpu S s, peak rss N MB` (with `--one-process` the peak is that of the process so far).
- **Steps** are processes of their own: `grafel stage-facts <lang> <root> <dir>`, `stage-resolve <lang> <dir>`, `stage-cross`, `stage-build`, `stage-analyze <dir>`, `stage-search <root> <dir>`. Each holds the `stage.lock` of the folder it writes.
- **Record of a complete index** (`<dir>/all.record`): `GPDONE`; sha256 of the text `<DONE_FORMAT> <analysis format> <pack path or empty>`; five-uvarint stamps of `run.record`, the three analysis files, and with a pack `search.vec` and the pack; sha256 of all before it. It is written after the search tables. Without a match both steps run again. `search.vec` holds entity numbers, so it and `all.record` are removed before a graph is rebuilt, and before the two steps run.
- **Folders:** `<dir>/<lang>/` as above minus the graph; `<dir>/cross/` with the files `cross` makes and its own old-form `entities.facts` and `links.facts` (CDK and needs); `<dir>` with the graph, `run.record`, `index.lock`.
- **Build input:** each language's `lean.facts` in the order java, typescript, python, blood, go, then `cross/lean.facts` (see "Graph facts of several languages").
- **Processes:** `cross` and the building each run as a process of their own (`grafel stage-cross <root> <dir> <lang>...`, `grafel stage-build <dir> <lang>...`; for one language `grafel stage-graph <dir>`), with the output of `grafel index` as theirs. Their exit code is that of `grafel index`; one stopped by a signal gives 1 and says so. A stage holds `<dir>/stage.lock`, so that one that outlives a killed run keeps the next run out.
- **`cross`** (`grafel.build.cross`): reads the languages' `lean.facts` and `syntax.extra`; its units keep their own old-form `entities.facts` and `links.facts` in `<dir>/cross/cdk`, `<dir>/cross/needs` and `<dir>/cross/docs`, and the join writes `cross/lean.facts`, `cross/open.txt` and `cross/inputs` in `<dir>/cross`. It may add links between any nodes, and nodes of its own (identity is kind, name, file and qualified name; one that a language already made is dropped, so its own qualified names start `cdk:`). It runs exactly when the graph is built. **Anything it starts to read must be listed in `cross/inputs`.**
- **`cross/needs.table.record`** (`src/index/units.blood`): the record of the table inputs of `needs` (`rules/inputs.json` and the files it matches). It begins with the 32-byte sha256 of the names of the run's files, each followed by a newline; then a uvarint count and the paths. Then the unit record's snapshot of those paths and of `rules/inputs.json`, its outputs, and the sha256 of all before. The same names give the paths from the record, with no search; only their stamps are compared. Other names, or a record of an older form, search again.
- **Graph record** (`<dir>/run.record`): `GPALL`; 32-byte sha256 of the language names and the options (`no calls`, `lean`); five-uvarint stamps, in order, of: per language `syntax.facts`, `lean.facts` (taken before `cross` reads them); the `cross` files and `cross/inputs`; the twelve graph files; then the sha256 of all before it. Stamps only, except the files listed in `cross/inputs` (what `cross` read besides the facts: a sha256, or `-` for a file that was not there, a tab, the path), whose content is hashed again (`+`: the file only has to be there). A language that ran again builds again. A language that is gone or new changes the list.

- **`<list>.seen`** (beside `cross/inputs`, `extra.inputs` and each unit's `inputs`): `GPLN1`; 32-byte sha256 of the bytes of the list; uvarint time in ns at which its stamps were taken; one stamp (five uvarints as elsewhere) for each line with a hash, in line order; sha256 of all before it. A line whose file has the same stamp and is not too fresh (its modification and status-change times are more than 2 s before the recorded time) holds without opening the file. Every other file is hashed as today, with its stamp taken before the hash. Lines `+` and `-` only look whether the file is there. When all lines hold and at least one file was hashed, the file is written again; a missing, damaged or foreign one makes all lines hash again, and a folder that cannot be written leaves the answer as it is. It is no input or output of a step and is not copied by `--from`.
- **Locks:** `<dir>/index.lock` for the whole run, `<dir>/<lang>/index.lock` while that language runs.
- A language that no longer has files keeps its folder, which nothing reads; if it comes back unchanged, it is reused.

## CDK (`grafel.cdk`, run by `cross`)
Reads AWS CDK apps (v1 `@aws-cdk/*` and v2 `aws-cdk-lib`) written in TypeScript. A repository whose TypeScript facts never name `aws-cdk` costs one scan of those facts.

**What is read.** No TypeScript file. The reader takes the syntax tree of a file from its `Z` row (above, the full syntax), lowers it to the small tree it runs (`src/systems/cdk/ast.blood`) and runs that on values that may be unknown. It reads from disk only settings: `cdk.json`, `package.json`, `tsconfig.json`, the rule table, and workflow definitions written as JSON files. The owner allows reading one certain source file again for a detail that would make every saved tree larger; no detail needs it today, and there is no function for it.

**What an unread file changes.** `seen` names only `typescript=Ie`: a TypeScript file that no app read concerns the step by its imports and its exported modules (and whether it has any export). Every file of the survey that imports CDK is in `seen.files`, so any change in it counts, also a new `new App()`; a file an app read is there too. A new or deleted file still runs the step. When the start file of an app is missing, every TypeScript file in its folder is in `seen.files`, because a class in any of them can be a stack.

**Apps.** One for each tracked `cdk.json` and each `cdk.json` above a file that names CDK (its `app` command names the entry); then every other file with `new App()` that is not a test. The start file, and what it imports inside the repository, is read from disk even when git does not list it (never from `node_modules`, `cdk.out`, `.git`, through a symbolic link or from outside the root): by the facts stage of TypeScript, once, into `syntax.extra` (above), as are imported JSON files. The stage says whether a start file was ignored or untracked (asked of git in one call) or missing. Imports follow relative paths, `tsconfig.json` `paths`, and workspace packages by the `name` of their `package.json`; JSON files read as their value. Relative `entry` and asset paths start at the `cdk.json` folder; `__dirname` is the file's folder.

**No start file.** When the file that `cdk.json` names does not exist: (1) if the root is a git worktree, read it from the main working folder when that has it. The main folder is found without starting git: `.git` names the worktree's git folder, and its `commondir` leads to the common `.git`, whose parent is the main working folder. (2) Else the app is every class of the `cdk.json` folder that extends `Stack`, `NestedStack` or `Stage` directly or through other classes, and that no other class of the folder creates (`new X(` in it). Each is run once with unknown props, its id is the class name and its scope is the app; a `Stage` comes before the stacks it creates. What their class files import inside the repository is read into `syntax.extra` as with a start file. Each entity of such an app has the property `start` = `not found, read from its classes`, and `index.log` has one line for all of them together. When there is no such class, the missing start file is reported as before.

**Values** are a known text, number or boolean, a resource, an object or list, a function, one of several (from a condition), a part of a document, or unknown with a name (`stage`, `env X`). A document part is a file path and the keys that led to it: `readFileSync` of a known path gives the file; `yaml.load`, `yaml.parse`, `JSON.parse` and `YAML.parse` of it give its root; `new OpenApiBuilder(x).getSpec()` and `OpenApiBuilder.create(x).getSpec()` are `x`; a member or index with a known key goes one key deeper. A document part counts as there (`!v` is false). Writing `x-amazon-apigateway-integration` into part `[paths, P, M]` with a known `P`, a known verb `M` and a `uri` gives a line in `cross/cdk/integrations.txt` (`file`, `P`, `M`, `uri`, tab separated); an unknown key, an option or another key gives no line. A condition the code does not decide runs both sides under its name (`stage=prod`, `stage!=prod`), which becomes the `when` of what is made there. Unknown constructs and methods are reported on stderr, once each.

**Custom resources.** A class with `calls` in the rule table (`custom-resources.AwsCustomResource`: `onCreate`, `onUpdate`) is read for its calls: a call whose `service` is `lambda` and whose `action` is `updateFunctionConfiguration` (either case) gives the settings of its `parameters.Environment.Variables` to the function named by `parameters.FunctionName`, as `addEnvironment` does. Another service or action gives nothing. A function that is not known is said in the report, and its settings are not made.

**One app at a time.** An app's trees are decoded, it is run, its result is written to `cross/apps` and everything of it is dropped; a file several apps share is decoded again . What all apps made is joined at the end, as before.

**Kept results** (`cross/apps/<first 32 hex of sha256(entry, 0, app folder)>.app`, our own): `GPCA`; a 32-byte key; the result of the app (entities before merging, links, export and physical names, reports, resource count); what it was made from; the sha256 of all before it. For an app without its start file the classes found (file, name, stage or stack) are part of the key too. The key is the sha256 of `CROSS_FORMAT`, the rule table, the tracked TypeScript paths and the paths of `syntax.extra`: a file added or removed runs every app again. Made from: the content id (sha256 of the saved tree) of each file the app loaded; each other file or place it asked about, as a line of `cross/inputs`; and each question about the functions of the other languages with its answer (the handler of a file, the `main` of a folder, the method of a Java class), so that a handler that moves in Java runs the apps that name it and no other. A result that holds is used; else the app runs and the file is replaced (written under another name, then renamed). Results of apps that are gone are removed.

**Bounded cost.** Whatever the program does, one app costs at most its budget, and the budget is given back before the next app:
- A function or constructor entered while it already runs, with every argument unknown or the same as then, gives unknown at once. Inside itself it runs at most 12 times, 3 when an argument is unknown.
- Nothing is answered from memory: construction code makes things, so two equal calls make two things.
- `limits` in the rule table: `steps` (2,000,000; a list or object operation counts its length) and `megabytes` (100, an estimate of what values and scopes take). Also: calls 60 deep, 40,000 instances, 2,000 rounds of a loop, texts 4,096 bytes, lists 20,000 items, objects 2,000 keys, a workflow 500 states. Reaching one is reported and the rest of that app is not read; what was made until then stays.

**The rule table** `rules/cdk/aws.json`: `classes` (by `module.Class`: what it makes, where code and environment are, links written as paths of the props), `methods` (by resource kind: a list of link kinds is a grant, a word names what the call does), `values` (event sources, targets, subscriptions, integrations), `names` (attributes that pass a name), `ignore`.

**Entities.** Name is the construct path, file and line are where the CDK class is created, qualified name `cdk:<app entry>:<path>` (with the line added when an id is not wholly known, written `${why}`). Properties: `app`, `origin` (`created`, `imported`), `when` (`always` or a condition), `physical` (the name the code gives, if any). A property equal to the usual assumption is left out; the table under "Facts left out" in "Graph facts of several languages" says what a missing property means.

| Resource | Kind | sub |
|---|---|---|
| table, bucket | `SCOPE.Datastore` | `table`, `bucket` |
| queue, topic, event bus | `SCOPE.MessageTopic` | `queue`, `topic`, `event-bus` |
| stream, delivery stream | `SCOPE.MessageTopic` | `stream`, `delivery-stream` |
| function, API, schedule, rule, state machine, pipe, ECS task definition, Cognito user pool | `SCOPE.Component` | `function`, `api`, `schedule`, `rule`, `state-machine`, `pipe`, `task`, `user-pool` |
| API route | `http_endpoint_definition` | `route` |

**Links** are written by `grafel.cdk` itself (`grafel.emit` has no extra properties). Properties: `bound` = `cdk`, `file`, `line` (the statement that makes the link), `when`, `note` (`redrive`, `dead-letter`, `index=x`, `via=file:line`, `handler=file:line`, `default-entry`), and `env` for the variable a name travels in (several joined by `,`). A `RUNS` link also has `target_file`, the path of the target's file. One link for each pair and kind: the first one's line stays, other places are listed in `also` (`file:line,...`). `filter` is the filter of an event source or subscription as JSON. `when = always`, `stages = -` and `file` equal to the file of the source node are left out.

**Workflows.** A state machine written as constructs (`next`, `when`, `otherwise`, `afterwards`, `addCatch`, `itemProcessor`, `branch`) or in the Amazon States Language (object, JSON text, `Fn.sub`, `JSON.stringify`, a JSON file; `${X}` from the substitutions) links to what its states run, from its own definition only. A link has `state` (the states that run it) and `position` (their places in reading order). The machine has the property `states`: states separated by `;`, each followed by where it leads (`>` next, `~` choice, `:` default, `!` catch, `*` each item, `&` branch).

**Properties of entities:** `pattern` (event pattern of a rule), `filter` (of a pipe), `states`.

**Names instead of objects.** `Fn.importValue(name)` of a name that an app of the repository exports (`CfnOutput` with `exportName`) is the exported resource; an imported resource made from it is that resource and is not listed again. An ARN or queue URL written as text in a policy or a workflow definition is a link when it names one resource whole by the physical name the code gives it (no `*`). Both are joined after all apps are read; a name that two resources carry joins nothing.

**Handler wrappers.** When a function's handler is a wrapper (its path has `node_modules/`, begins with `/opt/`, or names no file of the project), a variable of its environment named by `wrapper_settings` in `rules/cdk/aws.json` (`DD_LAMBDA_HANDLER`, `NEW_RELIC_LAMBDA_HANDLER`, `*_LAMBDA_HANDLER`, `ORIG_HANDLER`, where a leading `*` matches any prefix) names the handler. When its value names a file of the project, it takes the place of the handler; when it names none, the wrapper stays. The value is looked up in the function's code directory; the app or template root is tried only when that directory is unknown or escapes the project. When several names match, the first in the table's order is used. The same applies to `Environment: Variables` of CloudFormation and SAM templates.

**Compiled entries.** A Node.js function whose entry file or code folder is not in the graph (an entry or code folder git has is left as before) is looked for in source: the nearest `tsconfig.json` at or above the CDK file gives `outDir` and `rootDir`, and the entry replaces its `outDir` by `rootDir`, trying `.ts`, `.tsx`, `.mts` for `.js` and `.mjs`. Without `outDir` in the file, `dist`, `build` and `out` count as `outDir`, and the project folder and `src/` as `rootDir`. The handler is found when exactly one source file fits and has a function of that name; two sources, a missing function, Go, Java, Python and C# keep the outside name `?entry#handler`. The tsconfig and each candidate source file are looked at and their absence is kept with the app result.

| Kind | From → to |
|---|---|
| `RUNS` | function → Go `main` of the entry folder, TypeScript or Python handler function (also through a compiled Node.js entry), else file, else `?path` |
| `TRIGGERS` | queue, table (stream), topic, bucket, stream, schedule, rule, route, pipe, user pool → function, state machine, task, pipe or delivery stream; state machine → function, state machine, task |
| `MAY_READ`, `MAY_WRITE` | function, ECS task, state machine → table, bucket, stream (what its role or its state allows) |
| `SENDS_TO` | function, task, state machine → queue, topic, event bus, stream, function, state machine; topic, bucket, rule, queue, pipe → queue and the like |
| `PASSES_NAME` | resource → function whose environment holds its name, URL or ARN (`env`) |

**Not read:** apps written in JavaScript or in other languages, CDK code that is only in compiled packages under `node_modules`, AppSync, Lambda@Edge of CloudFront, CodeDeploy, workflow definitions in YAML, and values that exist only when deploying. A `cdk.json` added without any change to a source is seen at the next run that does anything.


**Stages (in `grafel.cdk`).** A stage is a `Stage` object (the outermost one), or a stack whose configuration names it: stacks of one class are copies when they all carry a different value of a property listed in `stage_props`, or, without one, a different account or region. Copies become one entity (name and qualified name `cdk:<app>:~<class>:<path inside the stage>`); stacks of one class that differ otherwise stay apart. Properties of every CDK entity: `stages` (all it is in; `-` when not part of a stage), `app_stages` (all of its app; `?` for one that is not known), `maybe` (stages where a condition leaves it open), `differs` (`key:stage=value,...;` for memory, timeout, schedule, enabled, physical name, environment, and links that are not in all its stages), `vars` (environment as written), `physicals`. `stages = -`, `app_stages = ?`, and `stages` equal to `app_stages` are left out. Every CDK link has `stages` (left out when `-` or equal to the stages of its app), and `maybe` when conditional. `grafel stages <dir> [--in s [--not-in t] [--differ] [--kind k]]` asks it; what cannot be decided is listed apart with the reason. Separate apps for the same code are not merged. `labels` (`id=label;...`) is the part in which the ids of one app's stages differ; `grafel stages` compares it without regard to case. An entity's name is its physical name (the end of an ARN), else the shortest end of its construct path that is unique in its app; `path` keeps the whole path (left out when equal to the name). A name with an unknown part never becomes a physical name; in the shown name it is `?` and `name_unknown` is set.

## Value follower (`grafel.values`, run by `cross` after CDK)
The value follower follows HTTP needs in Go, Java, TypeScript, Python and Blood, AWS SDK calls in Go, Java, TypeScript and Python, and queue sends and receives in TypeScript, Python and Go. Which calls exist are the tables `rules/needs/http.json`, `rules/needs/queues.json` and `rules/calls/aws.json`; following an address or a queue name is one piece of code in `src/systems/values/`.

**Offers made by calls.** `rules/needs/offers.json` names the modules (`modules`), the constructors of an app and a router (`apps`, `routers`), the route methods and their verbs (`methods`), where the path and first handler stand (`route.path`, `route.handler`) and the mount call (`mount.method`, its prefix and router arguments). A route call on a value of that table makes an endpoint node `http:<verb>:<path>` in the endpoint's file at the call's line, and an `IMPLEMENTS` link from the last handler argument (the last element when it is an array) to it. An anonymous handler is the node `handler of <verb> <whole path>` only when an endpoint was made for it, named after the address with all mount prefixes; all other functions without a name get no node. Mount calls join prefixes through app and router values, also across files and module exports; a mount without a path is `/`; a path variable `:name` becomes `{name}` and a lone `*` becomes `{}`. A router that is never mounted gives no endpoint and adds one to `a router is never mounted`; a mount prefix that cannot be followed adds one to `a prefix cannot be followed`. The offers of a run are also offers for its needs in the same run. The linker cannot know the mounts, so it keeps a node for every candidate handler; `needs` writes `cross/needs/handlers` (tab separated: file, line, name in the file, name with the mounts) and every `stage-db-cross` applies it to graph.db: a listed node takes the whole name; the others keep the name of their file, and one that had a whole name is given its local name back from meta.

**Described offers.** An endpoint that an OpenAPI file describes (`cross/docs/entities.facts`) is an offer too, unless code offers the same verb and address or the file is a test's. A gateway puts the name of the service in front of an address and the file does not know it: a request finds such an offer without its first one or two parts only when one of them stands in the path of the file; `api`, `v1` and unknown parts are left out freely. After those tries, a request whose host is not known also finds every offer that has up to three leading `api`, `rest`, `internal` or version (`v1`, `v2.1`) parts the request lacks, when fixed parts meet only the same fixed parts and open parts only open ones, and no part starts with `_`; a request with one fixed part only takes such an offer when another request of its file, to another address, meets by any try an offer whose file has the same nearest project folder (the nearest folder above with `package.json`, `pom.xml`, `build.gradle`, `go.mod`, `*.csproj`, `requirements.txt`, `pyproject.toml` or `manage.py`) as a whole address or with two or more fixed parts. All such offers are taken, for described and code offers alike.

**Service folders.** The nearest folder above a file with a manifest (`package.json`, `pom.xml`, `build.gradle`, `go.mod`, `*.csproj`, `requirements.txt`, `pyproject.toml` or `manage.py`) is read once per run from the names of `<dir>/files.run`, when the file is there. The names git leaves out do not count, so a manifest that git ignores gives no service folder; a new manifest that is not yet in git counts, and a deleted one no longer does. `needs_manifest_folders` puts those folders into a set and `needs_service_folder` asks only that set, without listing a folder. When `files.run` is missing or damaged, the folders are listed instead. A folder is answered as `.` for the root and `""` for none.

**Index stores.** `rules/needs/http.json` has a table `stores`: each entry gives a path `segment`, an optional list of `verbs`, and a `link` (`READS` or `WRITES`). The first entry that fits a request path counts, and the segment right before the matched segment is the index. A lower-case index gives a `READS` or `WRITES` link from the function to the shared datastore node (`SCOPE.Datastore`, sub `table`) of that name, with no endpoint. An index with an unknown part gives no link and no endpoint and adds `needs: open: index unknown (n)` to `open.txt`. An index part that is an environment variable (`${NAME}`, alone or inside a name such as `${PREFIX}-orders`) is resolved from the `vars` of each CDK function whose code reaches the call: each gives a link to the index its setting names, with the properties of AWS call links (`bound` = `sdk`, `for`, `stages`); a setting that stays unknown is `index unknown`. A default value written in the code is another address of the call. An index with a capital letter, or a matched segment with no segment before it, stays a request to an endpoint. An endpoint that offers the address wins over the store table. **Several addresses of one call.** Needs of one call (same function, line and verb) are compared: an address with no offer that is the last parts of an offered address of the same call (`/search` of `/orders/search`, or `/` of any) gives no open endpoint. Any other address without an offer keeps its open endpoint.

**What is read.** No source file: the calls trees of syntax.facts (above), `<dir>/graph.db.part` and the input files of `rules/inputs.json` (`go.mod`, Spring's `application.yml|yaml|properties` and TypeScript's `.env` files, recorded in `cross/needs.table.record` and checked as inputs of `needs`). Nothing unless some file imports a library named in the gates. Then the trees of those files, their folders, what they import and who calls them; models are built when first asked for and dropped when they hold more than 10 MB. Who calls whom is read from `graph.db.part` and the imports, in two rounds. What is written in test, script or tool code is taken as a value only by such code.

**Rows and graph tables read of a file.** `src/systems/values/index.blood`'s `scan_frame` reads row kinds `I` and `E` (111, imports and exports), `C` and `N` (119, called names; Go also takes its literals from `N`), `T` (131, type names; TypeScript also keeps spans for F owners), `M` (136, TypeScript function spans), `F` (139, TypeScript field types), `V` (143, loop variables of every language and TypeScript variable types), `P` (149, Java package), `B` (151, loop spans of every language) and `Z` (154, where the saved tree is); `build.blood` reads the `Z` tree (460) and applies the scanned `F`, `V`, `M`, `B` rows (16, 24, 47). A file is in `seen.files` only when its model is built (`need`, `model.blood:241`); a file that is not is judged by `marks.blood:mark_of` and `seen.blood:unread_concern`, which compare P, T, I, E, e, C, N and, through `f`, `v`, `m`, `b` and the `called` names, F, V, M and B, with the owner of each F, V, M and B row part of the key and of the name looked up; `Z` only marks the place of the tree and matters when the file becomes read. `graph.db` tables read of a file: `file` (`index.blood:42`; `aws.blood:226,254,256,322,324,328,330`; `aws_starts.blood:49,62`; `needs.blood:488`; `offers.blood:519,554`; `files.blood:185,194`), path, language and node of every file (a source change is announced by `files.changed`/`graph.changed`, new and gone files run every step); `node` (`wrappers.blood:74`; `aws.blood:252,254,256,289,322,324,328,330`; `aws_starts.blood:59,62`; `handlers.blood:5`; `needs.blood:488`; `offers.blood:519,554,580,590,592,593`; `sites.blood:131,140,147,318,327`; `files.blood:185`), `link` (`sites.blood:140,318`; `files.blood:194`; `aws.blood:289,326`; `offers.blood:590`) and `fact` (`needs.blood:488`): kind 7 nodes are in `seen.kinds`, the `http` facts in `seen.facts`, function nodes and call links by `asked`, `followed`, `wanted`, `called` and `roots`, and class links (3, 4) by `asked` of the parent; `field` is only deleted (`offers.blood:593`), not read; `meta` (`index.blood:30`) is the list of languages, not a file.

**Which facts have trees.** TypeScript of a repository that names `aws-cdk` also has them, with the full syntax, whatever `--no-calls` says. `grafel facts <lang>` asks git whether a tracked file of the language holds one of the `gates` texts; only then does it write `Z` rows, for every file. That answer is part of the key for reusing frames, and the rule files are in the program mark. A file that is read and has no `Z` row is reported as a limit.

**Client interfaces.** A method of a Java interface whose class has `@RegisterRestClient` or `@FeignClient` asks for the address its annotations give (`@GET`/`@Path` or `@GetMapping` and the other mapping annotations, with the same meaning as at an offer). The rule table leaves the fact `http` with value `<verb> <path>` on the method; the follower makes it a need from that method, to the endpoint that offers the address or to a shared open one. The interface makes no endpoint and no `IMPLEMENTS` link.

**Added.** `#{bean.getX()}` is the property of the bean's class; `${...}` inside a text is resolved or the call stays open; `@ConfigurationProperties`; record components; a variable of a package set anywhere beside it or by an importer; `application-<profile>.yml`, where a differing value gives one link per value with `profile`. Test, script and tool code (`side_folders` in the table) is linked with `code`, and passes no values to other code. A container task reaches the code of the folder its image is built from.

**Following.** Literals, constants of other files, `os.Getenv`, `System.getenv`, `process.env`, `os.environ`, `env("NAME")`, Django `settings.NAME` where the settings file reads `env("NAME")` or `os.environ["NAME"]`, NestJS `ConfigService.get`/`getOrThrow` (a default text of `get` counts only when no other value is known; an empty default is no name), Go `env:`/`envconfig:` tags, `@Value`, fields, constructor and function parameters through their callers, returns, object literals. A Python client defined on the class and copied to an instance field in `__init__` keeps its client. On a Python S3 client, `upload_file`, `upload_fileobj`, `download_file` and `download_fileobj` take the bucket by position (second for upload, first for download) or `Bucket=`. A call of a project function gives its return values, so an AWS input built by a helper finds its table, queue or bucket: a field set after the literal gives its last value, the first value of a several-value return is taken, and returns of different branches give a link for each. A helper of a library, a helper that calls itself, or a function with no return stays open. An address built with `String.format` fills each verb with `{}`; `URI.create` keeps its argument; a `StringBuilder` starts with its constructor text and the `append` calls before the use in its function, a branch giving its longest path without the query; a `UriComponentsBuilder` keeps its address through `queryParam`, `path` and `build` steps to `toUriString`. Go `aws-sdk-go` v1 operations are `Op`, `OpWithContext` and `OpRequest`; the last two name the operation before their suffix. An AWS value a Go client method receives from its caller, when the method is called through an interface, gives the link to that caller; two handlers of one client each get the link to their own address. 600 steps and 14 deep per address; reaching it is an open call with that reason. A value that may be two things gives one link for each.

**WebSocket clients.** In TypeScript or JavaScript, `new WebSocket(url)` asks for the address of `url` with verb `WS`; the address is normalized like an HTTP address, so its query and a trailing slash do not count. A second argument such as a protocol list is ignored. The same holds for `new ReconnectingWebSocket(url)` from `reconnecting-websocket` and for `WebSocket` imported from `ws` (default or named); `new WebSocketServer(...)` is not a request. A class named `WebSocket` declared by the project gives no request. The argument follows the same values, helpers and `.env` settings as an HTTP client, including `import.meta.env.NAME ?? 'ws://...'`, and an address that stays unknown gives no link. A `http:WS:<path>` endpoint offered by Django Channels is joined by the same `REQUESTS` link as an HTTP endpoint.

**Settings from .env.** A setting that TypeScript or JavaScript reads with `process.env.NAME` or `import.meta.env.NAME` takes its value from the `.env` and `.env.<name>` files of the folder of the file that reads it, or of the nearest folder above that has one. Files are read as dotenv reads them: `export`, quotes, `#` comments, blank lines, and `${OTHER}` expanded from the files. A value that is neither an address nor a path (a key, a number) is not used. Only the path of a value is used: its host, user, query and key never enter the graph, `open.txt` or `said.txt`. Files with the same path count once; different paths each give a value, at most three. `.env.example`, `.env.sample` and `.env.template` count only when no other `.env` file names that setting. Only files of the run's file list are read, so a git-ignored file is not read. Settings that CDK or a configuration file gives keep their value; Python and Java do not read `.env`. `.env` files are table inputs of TypeScript in `rules/inputs.json`, so changing one runs `needs` and gives the graph of a fresh index.

**Per function.** A call is resolved once for each CDK function whose code reaches it, with only the callers that function reaches and with its environment. Without such a function only a written or default name counts. A name joins the one CDK resource with that physical name, else an entity `cdk:name:<kind>:<name>`.

**Cognito user pools.** The admin operations of the Cognito user pool API (`AdminGetUser`, `ListUsers`, `AdminCreateUser`, `CreateGroup` and the rest in `rules/calls/aws.json`) take the pool by `UserPoolId`: a read gives `READS` and a write `WRITES` to the pool node `cognito:<path>` (kind 13, form 57, the user pool form). A pool named by a setting (`${COGNITO_USER_POOL}`) with no known value gives that node, as a bucket does. `InitiateAuth` and `SignUp` have only a `ClientId` and give no link.

**AWS setting names.** An AWS bucket, queue, topic or table name that is a setting (`${NAME}`, or a name with a setting part such as `${STAGE}-orders`) and has no known value gives one node of the resource's kind named `<service>:<path>` (`s3:${AWS_BUCKET_NAME}`). A node is shared inside one project, the nearest folder with a manifest (`needs_service_folder`), and never between two projects. A value known from CDK, CloudFormation, Terraform, `.env` or a literal wins: it gives the resource or `cdk:name:<kind>:<name>` node as before and no setting node. A template's setting that names no known resource, such as a resource of a type not in the CloudFormation table, counts as not given: a default written in the code wins, else the setting node. A written default counts only when no other value is known, and an empty default is no name. A path that keeps a parameter or other unknown part gives no link.

**Links** (`bound` = `sdk`), from the function that calls to the resource: `SENDS_TO`, `RECEIVES_FROM`, `READS`, `WRITES`. Properties: `file`, `line`, `also`, `for` (the CDK functions it holds for), `stages`, `code`, `profile`, `event` (`source=..;detail-type=..` or message attributes), `selected` (rules or subscriptions whose pattern lets it through; `?name` when the pattern cannot be judged; rules are not yet restricted to their bus). A property equal to the assumption is left out (see "Facts left out" above).

**Queues.** `rules/needs/queues.json` is written by the build from the `queues.yaml` of each library folder in `support/` (`src/support/queues.blood`; the one module's value is the kind, and the file is not in git). It names the modules (`pg-boss`, `bullmq`, `bull`, `amqplib`, `kafkajs`, `pika`, `kafka`, `confluent_kafka`, `github.com/segmentio/kafka-go`) with their kind, and for each kind the methods, the place of the queue name (`arg0`, `arg0.name`, `arg0.topic`, `arg0.topics`, a keyword, the instance the constructor made with `new`) and the action (`send`, `receive` or `none`). A constructor entry creates an instance with its name (`Queue(name)`) or receives itself (`Worker(name, handler)`). A handler that is a function or a method receives itself; a handler that only forwards to a parameter waits for its callers, as a wrapper does. A call links only when its receiver is a client of the library: its type, the import it names, or the value it was made from. Any other call with the same method name stays open and is counted by reason. A member of an element of a list is each of its values. Queue names with a varying part are written `{}-name`; a name that stays open gives no link and is counted by reason. A schedule carries `when = <cron>`.

**Parts.** The starting files are followed in groups that share a folder (`start_groups`: at most 400 in a group; a folder with more is split by the folders in it, small ones stay together as `folder/*`), each with its own engine; the loaded models and the index are shared, so a file is read once. The offers are one part of their own over all their files. The parts are joined by depth, then by the name of the group, then by their order in it, and give what one engine over all gives.

**Open calls** are in `<dir>/cross/open.txt` (`file:line`, operation, reason) and counted by reason on stderr.

**Found groups (`found.db`).** `grafel.values.found_write` writes what each group of starting files found, as `found.db` in the `cross/needs` folder: a SQLite file, written as `found.db.tmp` and renamed over `found.db`, all rows in one transaction. Its tables are `meta(key, value)` with `form` = `4`, and `found(start, data)`, one row for each group: `start` is the group's name (`Part.start`), and `data` is these fields in this order, as `grafel.wire` writes them: the start, the facts (each: file, function name, line, `gives`, `verb`, `path`, `when`, then depth, how, origin, gid, moved, base, call line, profile, event, code, also, when), the lost reasons in order, the reason counts that are not places (`lost_direct`), the lost places (file path, function number, reason, origin), the files (paths, sorted), the asked functions (node ids, sorted), the type names looked up (sorted, as text), the called names looked up (sorted, as text), the starting files, the reads (path and whole digest), and the offered groups (each: name, file, language, line, verb, path, route path, then a byte 1 and the handler's node id as text, or a byte 0). Numbers that are node ids are written as text in decimal. A file number of one run is written as its path; `found_read` gives it back through the index's path map. A group that names a path that is not there any more is left out. `found_read` gives nothing when the file is missing, damaged, or its form is not `4`.

**Which groups are followed.** `needs_unit` gives the concern of the edit (`Running.concern`) to `needs_http_facts`. With `all` concerned, or without `found.db`, every group runs. Else a group is taken from `found.db` when all of this holds: a row has its name; its starting files are the same paths; no `read <path>` key names a file in its reads; no `asked <id>` key names one of its asked functions; no `type <name>` key names one of its looked-up types; no `called <name>` key names one of its looked-up called names; and each file in its reads has the same `whole` digest (`grafel.steps.whole_of`). Any other group runs. The offers group is one more group, its starting files being the offer seed. The keys `followed`, `wanted`, `root`, `kind` and `fact` concern no group. A kept group gives its own called names to the new record. `found.db` is written anew at the end of each run with the rows of all groups, so a run that stops half way leaves the old file. `index.log` says `needs: followed N of M groups`: N groups ran, M is all of them.

## Graph facts (Java only)
`grafel index java <root> <dir>` writes `<dir>/syntax.facts` (as always) and `<dir>/lean.facts` (what linking hands to building). Go and Blood write the same bytes. All fixed-width numbers are unsigned little-endian; `uvarint` is as above. `NONE` is `0xFFFFFFFF`. No section is padded.

**Node kinds** (u8): 0 repository, 1 folder, 2 file, 3 type, 4 function, 5 (reserved: field, never a node), 6 route, 7 endpoint, 8 topic, 9 datastore. **Forms** (u8): 0 none, 1 class, 2 interface, 3 enum, 4 record, 5 annotation, 6 method, 7 constructor. Old names: file = `SCOPE.Component`/`file`, type = `SCOPE.Component`/form word, function = `SCOPE.Operation`/`method` or `constructor`, field = `SCOPE.Schema`/`field`, route = `Route`, endpoint = `http_endpoint_definition`, topic = `SCOPE.MessageTopic`, datastore = `SCOPE.Datastore`; rule nodes have the sub `rule`.

**Link kinds** (u8): 1 CALLS, 2 IMPORTS, 3 EXTENDS, 4 IMPLEMENTS, 5 CREATES, 6 ROUTES_TO, 7 SUBSCRIBES_TO, 8 PUBLISHES_TO, 9 MAPS_TO. `CONTAINS` is never stored: it is a node's owner (types, functions) and the field list. **Bound** (u8): 2 `type`, 3 `type, overload uncertain`, 4 `external`, 5 `unresolved`, 16+r `rule <rule r>`.

**Numbering.** Node 0 is the repository (empty name). Then, for each file in `syntax.facts` order, the folders of its path that have no node yet (outermost first) and the file. Then, again per file in that order, its named types in the order of their start (`(start, -end)`), each followed by its methods; a type or method with the same owner, name and parameters as an earlier one is that one (the first wins). Then rule nodes as linking meets them; a rule node is the same as an earlier one with the same kind, file and name (no file when the rule is `shared`).

**Names.** A node stores only its own name. The shown name of a type or function is the owner's shown name, `.`, and the own name, when the owner is a type; else the own name. (A type inside an anonymous class has an own name that starts with `.`.) The shown path of a file or folder is the names from the repository down, joined by `/`. A type's qualified name is the file's package, `.`, its shown name; a function's is the same followed by `(`, its parameters, `)`.

Line numbers of a rule node are those of its annotation. A node's `file` for a rule node that is `shared` is NONE, and it has no owner.

**`lean.facts`** (the output of linking): `GPLF`, u32 1, then records, each a tag byte and uvarints (a `?` marks "plus one, 0 = none"):

| Tag | Fields |
|---|---|
| `S` | length, bytes: the next string number. It comes before its first use |
| `R` | string: the next rule number |
| `N` | kind, form, owner?, file?, name, extra?, line, length: the next node number |
| `F` | owner node, name string, type string, line |
| `L` | source node, kind, bound, target (`2*node`, or `2*string+1` for outside the project), line |

Within a file, imports are written sorted by their full text.

**`lean.names`** (beside `lean.facts`, written by the same step): 32 bytes, the sha256 of one entry per node, in node order, for the nodes of kind 1 (folder), 2 (file), 3 (type), 4 (function) and 7 (endpoint). An entry holds the kind, form and owner's kind (255 for none), the shown name, the path, and the identity when the node has one. These are the columns the documents and CDK read; a line number is not one of them. An edit inside a function leaves it as it was; a rename, a move or another order changes it. The documents and CDK decide on it, and read `lean.facts` when they run. A language with a `lean.facts` and no `lean.names` is an index of an older program: they run.

## Graph facts of several languages
Extends "Graph facts" above; what is not said here is as there. `<dir>/<lang>/lean.facts` for each language and `<dir>/cross/lean.facts`.

**Node kinds** (u8): 0 repository, 1 folder, 2 file, 3 type, 4 function, 6 route, 7 endpoint, 8 message, 9 data, 10 cloud function, 11 workflow, 12 trigger, 13 other cloud resource.
**Forms** (u8), after 0 to 7 of the Java list: 8 struct, 9 alias, 10 object, 11 type, 12 function (a function that is not a method; for kind 3 a TypeScript function component, sub `function`), 13 service (kind 3, Blood), 14 test (kind 4, Blood), 16 queue, 17 topic, 18 stream, 19 event-bus, 20 delivery-stream, 24 table, 25 bucket, 32 function, 33 task, 40 state-machine, 48 rule, 49 schedule, 50 pipe, 56 api, 57 user-pool. For kind 2 the form is the language: 1 java, 2 typescript, 3 python, 4 go, 5 blood. A sub that is not listed stops the run with its name.
**Link kinds** (u8), after 1 to 9: 10 MAY_CALL, 11 RUNS, 12 SENDS_TO, 13 RECEIVES_FROM, 14 READS, 15 WRITES, 16 MAY_READ, 17 MAY_WRITE, 18 TRIGGERS, 19 PASSES_NAME, 20 EXPORTS, 21 CONTAINS (only when neither owner nor field list says it: none expected; counted and reported), 22 REQUESTS (a function to the endpoint that offers the address it asks for).
**Bound** (u8), after 2 to 5: 1 needs, 6 package, 7 module, 8 interface, 9 method set, 10 a function value, 11 receiver type unknown, 12 no such name in the package, 13 no such method on the receiver, 14 cdk, 15 sdk; 16+r a rule, **up to 239**. 240 to 249 are the reasons of Blood's unresolved calls: 240 `call of a value held in a local`, 241 `no function of this name in the namespace`, 242 `trait method: the type decides which one runs`, 243 `the type has no function of this name`, 244 `the namespace has no function of this name`, 245 `the path is not a namespace, type or constant of the package`, 246 `receiver is a type parameter`, 247 `call of a value held in a field`, 248 `the receiver's type has no method of this name`, 249 `receiver type unknown`. One that is not listed stops the run with its text.

**Nodes** as in Java, 26 bytes. `extra`: a function's parameters joined by `;` (Java only), a file's package (Java) or import path (Go), a rule node's rule id, else NONE. A Go method's owner is its type, and its file can be another one than its owner's. Own names have no owner in them: `Type.method` of Go, TypeScript and Python is the owner's name, `.`, the own name; when no such type is a node, the whole name is the own name and the owner is the file.

**Facts beside** (instead of a wide node or link): a section after the links of 12 bytes for each fact: subject u32 (a node, or with the top bit a link by its place), key u32 (string), value u32 (string). Sorted by subject, then key text. Subjects are only nodes of kinds 8 to 13, endpoints and routes of CDK, links with bound cdk or sdk, and Blood functions that have `needs` (that is the one key they have). Keys and values are those of the old properties, without `rule`, `bound`, `line` and a field's `type`, which have a place of their own. A fact equal to the assumption is left out, and the same fact twice at one node is written once.

**Facts left out.** Readers take a missing fact as the assumption below. For questions that read graph.db, `grafel.answers.stages`, `grafel.flow_from_db` and `grafel.impact` use these defaults too.

| key | what it says | when missing |
|---|---|---|
| `app` | the app a resource belongs to (its entry file) | not a resource of an infrastructure app |
| `origin` | `created`, `imported` or `named` | `created` |
| `when` | the condition under which the resource or link exists | `always` |
| `stages` | the stages the resource or link is in; `-` for none | `app_stages` when that is a list of stages, else `-` |
| `app_stages` | all the stages of the app; `?` when not known | `?` (not known) |
| `maybe` | stages where a condition leaves it open | none |
| `path` | the whole construct path | the name |
| `physical` | the physical name | the name |
| `physicals` | the physical names across stages | `physical`, else the name |
| `qname` | the qualified name; kept when it is not `cdk:<app>:<path>` (a merged stage group or an unknown path) | `cdk:<app>:<path>` |
| `file` | the file of a link's statement | the file of the link's source node |
| `labels` | the stage ids shortened to the words that differ | the ids as written |
| `differs` | what differs between stages | nothing differs |
| `vars` | the environment as written | none |
| `start` | why a start file was not found | the app started normally |
| `name_unknown` | the name has an unknown part | no |
| `pattern` | the event pattern of a rule | none |
| `filter` | the filter of a pipe, source or subscription | none |
| `states` | the states of a workflow | none |
| `also` | other places that make the same link | none |
| `env` | the variable a name travels in | none |
| `note` | why the link exists (`handler=`, `redrive`, ...) | none |
| `position` | the places of the states that run a link | none |
| `state` | the states that run a link | none |
| `for` | the CDK functions a call link holds for | none |
| `code` | the side folder kind (`test`, `script`, `tool`) | not side code |
| `profile` | the Spring profile of a value | no profile |
| `event` | the event fields a call sends | none |
| `selected` | rules or subscriptions whose pattern lets it through | none |

Other keys (`columns`, `created`, `changed`, `schema`, `operation`, `runs`, `guard`, `by`, `transaction` and the like) belong to one unit and say nothing when absent.

**Links.** 12 bytes as in Java. One link for each source, kind, target **and equal facts beside**; where these differ, links stay apart, sorted by their facts as text. `count` as in Java.

**Numbering.** Node 0 is the repository. Then the parts in the order java, typescript, python, blood, go, each with its nodes in its own order; a folder that an earlier part had is that one (same owner and name) and gets no new number. Then the nodes of `cross`, CDK's before those of the value follower, each in the order written.

**`cross/lean.facts`** has records as `lean.facts`, and names nodes of other parts by a reference: uvarint part (0 = its own, else 1 + place in the order above), uvarint local number in that part's `lean.facts` (counted there with its own folders and repository node 0). New record tag `P`: subject (0 node, 1 link: the last one written), key string, value string. New record tag `X`: part (uvarint, not 0), local node number in that part's `lean.facts` (uvarint), key string, value string: a fact beside that node of a language, written to `graph.db` with `seq` -2.
- An entity of a cross unit whose old identity is that of a node of a language (kind and name, no file) is not written as a node of `cross`: its facts are `X` records beside that node, and links to it name that node.
- CDK's result is read from `entities.facts` and `links.facts` in the old form. Its links name others by the 16-byte id of the old form. The step finds them by working out that id for the nodes of the parts (kind, name, file, qualified name: `grafel.key`), and keeps only those it needs. **A link to a node of a language that is not in this run is left out and counted by kind on stderr.**
- The value follower reads who calls whom from `graph.db.part` and the parts' `lean.facts`.

Each language's linking writes its `lean.facts` directly; only `cross` keeps the old `entities.facts` and `links.facts`.

**Algorithms** read links between nodes, and owners where a type or file contains a function; fields are no nodes. They read them from `graph.db` (see "Questions from graph.db" below).

### Details of the parts
What the text above left open, or what would have lost something.

**Parts.** A part's place is fixed: java 1, typescript 2, python 3, blood 4, go 5; 0 is "my own". Every `lean.facts`, also the cross one, starts with its repository node (local 0), which is node 0 of the graph. Strings and rules are each part's own numbers.

**Records.** `P` comes right after its node or link; its key and value are string numbers (`S` before first use), as all strings. In `cross/lean.facts`:
- `N`: `owner?` and `file?` are two uvarints each, part and number plus one; none is `0 0`.
- `L`: source is part and number; target is part, then `2*number`, or part 0 and `2*string+1`.
- `X`: part, local node number (not plus one), key string, value string.
- `F` is not written.

**Go nodes.** In `go/lean.facts`: the repository; then for each file in `syntax.facts` order its new folders and the file (form 4, `extra` the package's import path, which may be empty); then, per file in that order, its types in the order of their start, each followed by its interface methods (and its `F` records: all fields, also embedded ones, one per type node and name, the field's line); then, per file in that order, its declared functions in the order of their start. Forms: interface 2, struct 8, alias 9, type 11; a function with a receiver (also an interface's) 6, without 12. A function whose receiver's type is found belongs to that type and has its own name; else it belongs to its file, and `Type.name` is the own name. One node for each kind, owner, file and name (the first).

**Go links**, per file: what each type embeds (embedded interfaces, then embedded fields; `type`, or `external` with the `ext:` text), then the imports from outside the module sorted by full text (line 1), then the rows in order of start: `CREATES`, each `CALLS` followed by its `MAY_CALL`s, and the `MAY_CALL`s of composite literals.

**Bounds.** Unresolved Go calls have eight reasons, not four: 10 `a function value`, 11 `the type of the receiver is unknown`, 12 `the name is not declared in the package`, 13 `the type of the receiver has no such method`, 251 `not described`, 252 `an embedded library type may have it`, 253 `ambiguous between two embedded types`, 254 `the type has no such method`, 255 `the package declares no such name`. So, with the Blood reasons above, rules are 16 to 239. (254 occurs in Go's own standard library.)

**Unknown calls.** An unresolved `CALLS` link is kept as `?name` only when the language has a function node (kind 4) with that own name in the project; the others are left out. A function with `n` left-out calls has the fact `calls left out = n` (`seq` -1, beside the node). `callees` and `flow` show a kept `?name` as `?name  not resolved, N functions have this name`, where `N` is the number of functions of that own name in the language, and `callees` ends with `and n calls of unknown things` for the left-out fact.

**Qualified names** (for identities and checks): Java `package.shown(params)`, with the dot also for an empty package; Go `importpath.shown`, or `shown` alone when the path is empty.

**TypeScript, Python and Blood** (written straight to `lean.facts`):
- The qualified name of a type or function follows from the rest: TypeScript and Python `path#shown`, with `:` and the form's word after it for a type; Blood `package.shown`, where the package is the file's `extra`. A node whose qualified name is different keeps it whole in `extra`; else `extra` is none.
- A field of a module (no type) is owned by its file and its own name is its whole name. So the owner of a field is a type or a file.
- Their fields have no type: the string is empty. A Blood field's qualified name is that of its owner type (nothing for a file), `.`, its own name.
- A rule node with no file (`shared`) is one node for all parts. The file says nothing about its language; where the old graph's language is wanted, it is that of the first part (java, typescript, python, blood, go) that links to it.

**CDK and named resources.** Kind and form by sort: queue 8/16, topic 8/17, stream 8/18, event-bus 8/19, delivery-stream 8/20, table 9/24, bucket 9/25, function 10/32, task 10/33, state-machine 11/40, rule 12/48, schedule 12/49, pipe 12/50, api 13/56, user-pool 13/57, route 7/0. A linking rule's node (sort `rule`) keeps form 0 and has its rule id in `extra`; a CDK route is told from it by `extra` being none.
- A CDK node's owner and file are its file node; a named resource has neither. Line and length as elsewhere.
- `cross` writes the folders and files of CDK's paths itself (form of the file: its language, typescript 2; `extra` the empty string). When building, a folder or file with the same owner and name as an earlier one is that one.
- Facts beside each of these nodes: all its old properties but `rule`, `bound`, `line`, `type`, **and `qname`**, the old qualified name. Without it the stack group and the app of a CDK resource's identity would be lost. CDK's links that name a resource by identity are resolved with it.
- One node per old identity (kind, name, file, qname), the first; when a language part has a node of the same identity (kind and name, no file), that node is used and no node is written. CDK's links are written before the needs' links, both in their old order.

**The units' links** are written by the join after CDK's, in the order of the units' records; links of a language part keep their own identity.

**Algorithms** work on: every stored link whose target is a node (its count is not used), plus one `CONTAINS` edge from the owner to each type or function whose owner is a type or a file. All nodes take part; `modules` counts no module for the repository and folders. **Flows** number the nodes that have links in the order of their identity (the first 8 bytes of SHA-256 of `kind\0name\0file\0qname\0`) before doing anything, so that every tie falls alike, and print the graph's node numbers.

## Units of `cross`
`grafel index <root> <dir>` runs the stage `cross` as units, each a process of its own, one after the other:
`stage-step <step> <root> <dir> <folder with a result of CDK|-> <langs>` runs one step.
1. `cdk`: CDK (or the folder `--cdk` names) into `<dir>/cross/cdk/`: `entities.facts` and `links.facts` in the old form, `inputs` (what CDK read, as `cross/inputs`), `said.txt` (its lines on stderr), `integrations.txt` (OpenAPI integrations written by the code, tab separated: `file`, `P`, `M`, `uri`), `unit.record`. It runs when its record does not hold; otherwise it is kept and says what it said. With `--cdk <folder>` it always runs, and CDK keeps its own results in `cross/apps` as before.
2. `needs`: asks `<dir>/graph.db.part` and the saved trees, runs the value follower for `rules/needs/http.json`, `rules/needs/queues.json`, `rules/needs/offers.json` and `rules/calls/aws.json`, and writes `<dir>/cross/needs/` (`entities.facts`, `links.facts`, `inputs`, `open.txt`, `said.txt`, `handlers`, `unit.record`). Its inputs are the languages' `syntax.facts` and `lean.facts`, `cross/cdk/entities.facts` and `links.facts`, the rule tables, and the table inputs of `rules/inputs.json` (kept in `cross/needs.table.record`); what it read besides is listed in its `inputs` and checked as `cross/inputs` is. Each route call of `rules/needs/offers.json` becomes an endpoint node (kind 7) and an `IMPLEMENTS` link from its handler. Each HTTP need becomes a `REQUESTS` link from its function to the endpoint node (kind 7) that offers the address, at the call's place, with facts `base` (the setting the address starts with, as `${NAME}`), `matched` (`without /prefix` when one or two fixed leading parts of the request were left out to match) and `one of` (when several endpoints offer the same address). A fixed path part wins over a variable one; an address with no offer gets a shared open endpoint node `http:<verb>:<path>` with no file. A need that fits the store table of `rules/needs/http.json` instead gives `READS` or `WRITES` to the shared datastore node of its index, with no endpoint; an index that is an environment variable is resolved through the CDK functions that reach the call, and an unknown index is left open as `index unknown` in `open.txt`. Each AWS call becomes a `SENDS_TO`, `RECEIVES_FROM`, `READS` or `WRITES` link to the CDK, CloudFormation or Terraform resource its name, ARN, URL or setting means, else to an entity `cdk:name:<kind>:<name>`, or to a setting node `<service>:<path>` when only a setting names it. A need that is only a variable gives no node and is counted by reason in `index.log`. Test code and the endpoint's own file give no link.
3. `docs`: the documents into `<dir>/cross/docs/`: `entities.facts`, `links.facts`, `inputs`, `open.txt`, `said.txt`, `unit.record`, and `classes.record`, the last file looked into of each `.json`, `.yaml`, `.yml`, `.xml` and `.sql` file of the run that is not in `cdk.out`, and of each `.tf` and `.tfvars` file that is not below `.terraform/`. For an API document it also reads `cross/cdk/integrations.txt` (an input of the step, so a change runs it): a line `file, P, M, uri` is taken as the `uri` of that path and method, unless the file itself has its integration. An OpenAPI endpoint with an `http` or `http_proxy` integration links `ROUTES_TO` to the code endpoint that offers the URI's path (scheme, host, port, query and fragment left out; `/` when the host has no path) and its `httpMethod` (the outer verb for `ANY` or none), both normalized by `oa_norm_path`; when several code files offer that address, the one sharing the longest folder path with the OpenAPI file wins and a tie gives no link. When no code offers the inner address the link to the code offering the outer address stays as it was, as it does without an HTTP integration or with a function integration; a wildcard path such as `{proxy+}` gives no inner link. `classes.record` is `GPDC2`; count; per file: path, byte "is there", when it is there its stamp (five uvarints as elsewhere), and kind byte: 0 nothing, 1 API document (OpenAPI or Swagger), 2 change log (Liquibase), 4 template (CloudFormation or SAM), 8 Terraform (`.tf` or `.tfvars`); the bits add when a file is more than one; sha256 of all before it. A file whose stamp is the recorded one is not read again; only changed or new files are read to find their kind, and a file that is gone leaves the kind lists. What the unit gave is kept when no file of a kind other than nothing changed; `unit.record` still decides the links to code and the other inputs. A change log change runs `lq_write` again over all change logs, so an included chain is read as a whole. A Terraform change reads all `.tf` and `.tfvars` files of the run together through `tf_resources`, and writes a node for each resource whose type is in `rules/documents/terraform.json` (`support/cloud/aws/<service>/terraform.yaml`, joined by the build, the same sections as `cloudformation.yaml`). A node has the facts and links of a named resource (`app` = the root folder, `path` = the module path and `type.name`, `physical` when its name is known), no node for a type that is not in the table, and an unknown type counted in `said.txt`; a file that does not parse gives a line in `open.txt` and the other files still count. `.terraform/` and `.tfstate` files are never read. Each run writes to `index.log`: `docs: looked into N files, M are documents`, where N is the number of candidate files opened to find their kinds and M is the number of files of kind other than nothing.
4. `templates`: reads `<dir>/graph.db.part`, takes the classes with a fact `template` or `selector`, and reads each template beside the class with `read_html` and `template_uses` (`src/documents/`). Each template file is a file node, and `<dir>/cross/templates/` holds the links: the class `IMPORTS` its template at the class line; the template `CREATES` each component, directive or pipe whose selector it uses at the template line; and the template `CALLS` a method of its component, or of a project base class reached by `EXTENDS`, at the template line. A selector with `[ ]` matches the attribute in the brackets and a comma list each part; `|name` matches a pipe. With the same selector on several classes the nearest folder wins and a tie gives nothing; a use no selector matches gives nothing; a template that cannot be read gives a line in `open.txt` and no link. Its `inputs` names the template files it read (or `-`), and `seen` names the template and class files, the facts `selector` and `template`, and the class files as read.
   It also reads Android layouts (`res/layout*/<name>.xml`, a file node for each): a method that names `R.layout.<name>` IMPORTS each layout of that name in its own module (`src`-relative module, so two modules keep their own layouts), a layout that includes `@layout/<name>` IMPORTS that layout in its module, and a literal `android:onClick` TRIGGERS the method of the class that sets the layout with `setContentView` or `inflate`, or else the class of `tools:context`; a missing method, a data-binding value and a layout of another module give no link.
5. `files`: reads the rules of `rules/files/*.json` (written by `tools/build.sh` from each `support/**/files.yaml`) and the files of their endings, from the file list of the run (`src/systems/files/`). A rule says where a file holds SQL (`take: sql`: the tables of the element's text, `READS` or `WRITES`), reads a whole SQL script (`take: script`, no `at` and no `from`: the text by `sql_script`), or gives the name of another file (`take: file`: the last part of the text's path, linked by its `emit` kind to the file of that name). `at` is one element name or a list of them. `when` (a map of a child's name to texts) keeps the elements whose child has one of them; `from` names the child that is taken, found at any depth (the element itself when there is none); `take: table` gives the text as a table name (the last part of a dotted name; `${...}` gives none), linked by `emit`. `root` names the first element of the file a rule applies to: another file of its ending is left after reading its first 2 KB, with no tree and no node. `function` (`{type: {of: mapper, attribute: namespace}, name: {attribute: id}}`) says that the links of a statement start at a method and not at the file: the type is named by that attribute of the root element (or first element) of that name, the method by the statement's attribute, and both are looked up in graph.db by the type's qualified name and the method's name; no type or method gives the file node, and overloads each give a link. The text of a statement with a function includes all inside it (`if`, `where`, `foreach`) and expands an `include` with the text of the `<sql>` of its `refid`; `#{...}` is a value and `${...}` is no table name. Its `seen` names the language of a type found, its types looked up, and the type's Java/other source file as a `root`; a type looked up but not found names every linked language so its arrival runs the step. `support/data/pentaho/files.yaml` is the example of XML rules, `support/data/sql/files.yaml` of a script, `support/jvm/mybatis/files.yaml` of a mapper. A script's file CREATES each table and view it creates, a view READS the tables its query reads, and the file READS and WRITES what it and its functions do; names lose their schema, lines count from 1, text that is no UTF-8 is read with replacement, and a script with nothing to say gets no node. Two scripts that create one table give two `CREATES` links to one node. Each file that says something is a file node (`SCOPE.Component`, sub `file`), each table or view a shared `SCOPE.Datastore` node, so the tables of another language meet it. A file name that two files share gives the one with the most equal parts at the end of the written path and the candidate's path (a placeholder part `${...}` equals nothing and ends the comparison; `\` is read as `/`), then the longest folder path in common with the file that names it, then the folder of the naming file itself; two equal in all three give nothing. A query with no table gives nothing, a file of an XML rule that is no XML gives a line in `open.txt`. Its `inputs` are the rule tables and the files of the endings; `cross/files/` holds `entities.facts`, `links.facts`, `inputs`, `open.txt`, `said.txt`, `seen` and `unit.record`. Its links use the bound `cdk`, the only one the join takes for a unit of `cross`.
6. `stage-lean-join <dir> <langs>`: writes `cross/lean.facts`, `cross/open.txt` and `cross/inputs` from the units (and `cross/join.said`, the lines it says, which a kept join says again; its `join.record` names the units' files and the `lean.facts` of every language, since cross numbers the nodes of all of them), the same bytes as one process wrote them: CDK's entities and links first, then each language's in the order of `langs`; a resource named by two languages is one node, the first; the table line of `inputs` once, then the Go modules, then the rest; the Go modules and the table line only when some language has an AWS call (a unit with none still lists its Go modules, as one run did). Removes the folders of languages that the run does not have (`cross/<lang>`).

**`cross/join.due`** (empty, a file of its own): says that `cross/lean.facts`, `cross/open.txt` and `cross/inputs` are older than the languages' facts. It is written by `lean_join` (`src/index/index.blood`) when no step was due and `cross` keeps its rows (`rows_kept`): the join is then skipped and so is `stage-db-cross`, because the join would number the same nodes. While the file is there, `lean_ok` is false, so every run takes the path that judges the steps and asks for the join again, and a run that writes graph.db whole always joins first. A join that runs removes it when it is done. `cross`'s two post-steps (the handlers of `cross/needs/handlers` and the documents of `cross/docs`) run in `stage-db-search`, on a part only.

**Liquibase kept** (`<dir>/cross/docs/liquibase.kept`, not an output of the unit): `GPLQ`, the key (32 bytes), then the ents, links and inputs of `lq_write` (each a length and bytes), the open lines (count and strings), the table count (uvarint), and the files the change logs name (count; each a path, a byte 1 and its stamp before it was read, or a byte 0 when it was not there); sealed as `files.record` is. The key is sha256 of a version byte and, for each change log in sorted order, its path and its stamp in this run. A file with another key, or one whose named files have come, gone or changed, a damaged and a missing one are made anew, without a message. With no change log the file is removed.

**SQL table uses** (`src/documents/sql.blood`): `sql_uses(text) -> Vec<SqlUse>` reads `select`, `with`, `insert`, `update`, `delete`, `merge` and `truncate`. Each `SqlUse` is `{ table, write, line }`, line counted from 0 in the text, one for each table and kind, at its first line, in text order (`from claim a join claim b` on one line gives `claim` once). A text counts only when its first word is one of those seven words. Placeholders (`{0}`, `%s`, `${t}`, `:t`, `@t`, `?`, also as the second part of `s.{0}`) are no names. The words `the`, `a`, `an`, `this` are no tables, also when quoted, since the quotes are gone by then. A `from` after a function's bracket (`extract(year from d)`) and after `distinct` (`is distinct from`) starts no source. Names lose their quotes (`"x"`, `` `x` ``, `[x]`) and keep a schema when one is written. A WITH part's name is not a table, also with `RECURSIVE` and when used before a later WITH part; `from (select ...) x` gives the tables inside and not `x`; comma sources and joins each give their table; `delete from t` and `truncate table t` give `t` write; `merge into t using s` gives `t` write and `s` read; comments and text literals give no table. Liquibase reads the same tokens and qualified names. A table node (kind 9, form 24) is named by the plain table name, without a prefix, whether a migration, an entity class, an ORM model or an SQL text names it.

**SQL script parts** (`src/documents/sql_script.blood`): `sql_script(text) -> Vec<SqlPart>` reads a whole SQL file. Each `SqlPart` is `{ made, name, line, uses }`, with `made` of `SqlMade` (`Table`, `View`, `Function`) or `.None`; names keep their schema, lines count from 0, and `uses` are `SqlUse` in text order, once for each table and kind. It gives one part for each `CREATE TABLE` (also `UNLOGGED`), `CREATE VIEW` (also `MATERIALIZED`) and `CREATE FUNCTION` in text order, and then at most one part with `made .None` for the query and DML statements outside them when they use tables. A table reads each `REFERENCES` table and the query of `CREATE TABLE ... AS`; a view reads its query; a function reads its body in `$$`, `$TAG$` or a quoted text statement by statement, also inside `begin`, `if`, `loop` and `for r in select ... loop`. A temporary table has no part, its name is no table in the rest of the file, and its own reads belong to the outside part; `CREATE INDEX`, `SEQUENCE`, `SCHEMA`, `ROLE`, `TRIGGER`, `ALTER`, `DROP`, `COMMENT ON`, `GRANT` and `SET` give nothing. Broken text gives no failure.

**Unit record** (`<dir>/cross/<unit>/unit.record`, written last, removed first): `GPUNIT`, sha256 of the unit's name; for each input, a flag and when there is one its stamp (size, times, inode, device) and its sha256, taken before the unit read it; the same for each output, taken after it wrote it; then the sha256 of all before. A unit does not run when every input's stamp is the same or its content is the same, every output is still as it was left (same rule), and the files in its `inputs` hold. **CDK's result changing is an input**, so the needs and join units run again then, and no other. A changed file in a language therefore runs the needs unit again.

**The graph record** (`run.record`, see "Several languages") names the units' files too, after `cross/inputs`: `cross/open.txt`, `cross/cdk/{entities.facts,links.facts,inputs,said.txt}`, `cross/needs/{entities.facts,links.facts,inputs,open.txt,said.txt}` and `cross/docs/{entities.facts,links.facts,inputs,open.txt,said.txt}`. A damaged file there makes the graph run again; the stages do not trust the folder on its own.

**Not changed:** `--one-process` (the same steps run in one process), `--no-calls` (the needs unit follows only HTTP needs, and the join), and `--cdk <folder>` (CDK's unit copies that folder's two files).


## Documents (`src/documents/`)
JSON, YAML, XML and HTML become one `grafel.documents.Tree`. Node 0 is a list of top-level nodes; a map or an element is a `MAP` whose key is its key or tag name, with children in order. An element's attributes are `TEXT` children keyed `@` plus the name with the value as their text (empty when there is none); its text is a `TEXT` child keyed `#text`, trimmed, at the element's line. HTML keeps tag and attribute names as written, including Angular `*`, `(`, `[`, `]`, `#`, `@`, `.`, `:` and capitals. `read_html(bytes)` treats the void elements (`area base br col embed hr img input link meta source track wbr`) as empty, takes unquoted, single- and double-quoted values, skips comments, doctypes and CDATA, and opens a tag on `<` only before a letter, `/` or `!`. A closing tag closes the nearest open element with that name and all elements open inside it; a closing tag nothing opened is ignored. A new `li`, `tr`, `td` or `option` closes the previous open one, `script` and `style` hold their content as one text without reading tags inside, an element still open at the end of the file is closed, and nesting deeper than 500 reports `Bad` at its line. `read` uses it for `.html` and `.htm` names.

**HCL** (`src/documents/hcl.blood`, `hcl_expr.blood`, `hcl_template.blood`): `read_hcl(bytes)` reads a Terraform/HCL file into the same `Tree`. The root is a `MAP` whose children are the file's entries in order, each at its line: every block has key `block` (blocks keep that key when they repeat), every attribute has its name. A block is a `MAP` with `type` (text), `labels` (a list of texts) and `body` (a map like the root). Expressions use node tags: a plain string (`TEXT`), number (`NUMBER`), true/false (`BOOL`) or null (`NULL`) has no tag; `!ref` is a list of name texts (`var.env` is `["var","env"]`); `!text` is a list of literal text nodes and expression nodes (strings and heredocs with interpolation); `!call` is the name text then the arguments; `!if` is the three parts of `c ? a : b`; `!op` is the operator text then one or two operands; `!for` is a map with `names`, `in`, `key` (only with `=>`), `value`, `if` (when given) and `list` (a bool); `!at` is the value then each step, with `*` as a splat text. Lists and object/map constructors have no tag. `#`, `//` and `/* */` comments are outside the tree and are text inside strings and heredocs. In templates `$${` and `%%{` give literal `${` and `%{`, and `%{ ... }` directives stay plain text. `<<EOT` and `<<-EOT` heredocs are text with interpolation; the `<<-` form removes the common indentation. `dynamic` blocks are ordinary blocks. Broken input or nesting deeper than 100 gives `Bad` with the line.

**Terraform resources** (`src/systems/terraform/`): `tf_resources(files)` takes a map from path to bytes and returns a list of `TfResource { root, module, type, name, attrs, file, line }`. The root folders are the folders with `.tf` files that no module of the project names as its source (a local source is resolved from the module's folder; any source that is no folder of the project gives unknown outputs). All `.tf` files of one folder are one module. `root` is the first root folder that reaches the module, `module` is `""` for its own resources and `module.<name>` (with `[<index>]` or `["<key>"]` when counted or repeated) for resources of a module, `type` and `name` are the labels of the `resource` block, `file` is the block's file and `line` its line. Resources come in the order of sorted root folders, each module's own resources and then its module calls in file order, resources in file order, and each expanded instance in count index or sorted `for_each` key order.
`attrs` is a `Tree` of computed plain values: a map of a resource body, lists, texts, numbers, booleans and nulls. A nested block is the block type (or the label of a `dynamic` block) mapped to a list of its body maps; a `dynamic` block makes one body for each known `for_each` value with `each.key` and `each.value`, none for an empty value and one when unknown. An unknown value is a `TEXT` node tagged `!unknown` whose text is `{name}`, also inside interpolation (`"${var.env}-dispatch"` gives `"{env}-dispatch"`). A reference to a resource attribute is a `MAP` node tagged `!resource` with key `resource` (the `NUMBER` place in the returned list) and key `attr` (the attribute name, `module.name.output` resolves through the output, and `jsonencode(x)` keeps `x` as a tree). `count = 0`, an empty `for_each` map or list, or a `variable` with no value make no instance or an unknown; an unknown `count` or `for_each` makes one. `terraform.tfvars` and `*.auto.tfvars` in the root folder override variable defaults (auto files override `terraform.tfvars`, later auto names override earlier). An unknown function, a data source, and a circular local, module or output are unknown; at most 5000 resources are kept and modules stop after 20 calls deep. The functions are `merge`, `concat`, `format`, `join`, `split`, `lower`, `upper`, `replace`, `trimspace`, `coalesce`, `try`, `lookup`, `length`, `toset`, `tolist`, `tomap`, `tostring`, `jsonencode`, `jsondecode`, `element`, `keys`, `values`, `flatten` and `distinct`.

**Template uses** (`src/documents/template.blood`): `template_uses(tree) -> Vec<TemplateUse>` reads a template tree from `read_html`. Each `TemplateUse` is `{ kind, name, line }` with kind `TAG` (an element's tag), `ATTRIBUTE` (an attribute's name without leading `*`, `(`, `[` or trailing `)`, `]`), `PIPE` (a name after a single `|`, not `||` or inside a string) or `METHOD` (a name before `(` in an attribute whose name begins `*`, `(`, `[` or in `{{ }}`, standing alone with `this.` allowed and not a keyword). Uses come in file order, once per line.

## graph.db (`grafel index <root> <dir>`)
A SQLite file, the graph: every question reads it. It is written by every `grafel index`. It holds
the same nodes, fields, links and facts, as rows, and the tables of the files, their imports and their modules that the
value follower asks (see "Ask the graph"). Written by `src/store/db_*.blood`; read with Python's
`sqlite3` or any SQLite reader.

**Schema**:
```sql
create table node(id integer primary key, owner int, file int, kind int, form int, line int, len int, name text, extra text, key int, ord int);
create unique index node_key on node(key);
create table field(id integer primary key, owner int, line int, name text, type text);
create table outside(id integer primary key, name text unique);
create table link(src int, kind int, dst int, seq int, line int, n int, bound int, primary key(src, kind, dst, seq)) without rowid;
create table fact(subject int, seq int, key text, value text, primary key(subject, seq, key)) without rowid;
create table meta(key text primary key, value text) without rowid;
create table file(id integer primary key, path text, lang text, node int, names int, names_len int, tree int, tree_len int, tree_nodes int, source int, folder text, stem text, digest int, frame int);
create table import(file int, seq int, name text, primary key(file, seq)) without rowid;
create table module(name text, file int, primary key(name, file)) without rowid;
create index node_name on node(name);  create index node_owner on node(owner);  create index node_file on node(file, ord);
create index field_owner on field(owner);  create index link_back on link(dst, kind, src);  create index link_cross on link(src) where seq >= 1000000;
create unique index file_path on file(path);  create index file_folder on file(folder);  create index file_stem on file(stem);
create index file_lang on file(lang);  create index file_of_node on file(node);  create index module_file on module(file);
```
- **Node ids** are the node numbers of `lean.facts` plus one: the repository is 1, and 0 is never a node. A NULL `owner`, `file`
  or `extra` is NONE. `node.kind` and `form` are the numbers of `lean.facts`. **The nodes of `cross` have ids from 1,000,000,000**
 , in the order they are written; a folder or file of `cross` that a language has is that node, as before.
  **Ids last across an edit**: a language node whose `key` is kept by an edit keeps its id; a new key gets the next
  free id below 1,000,000,000. `cross` nodes are written again after each edit and their ids are not kept, except a folder,
  which stays while any language or `cross` node is in it. Nothing may depend on the order
  of ids: the order of a file's nodes is `ord`, the order of the files is their path (see the questions).
- **`link.line`** is the line of the link less `node.line` of its source (it may be negative: an annotation above its function).
  A source with no line (0: shared nodes, folders, files) keeps the absolute line. The line of a link is therefore
  `link.line + node.line` of its source, and a move of a function's start moves none of its links' rows. The digest of a
  file's rows (`digs` in an edit) still takes the absolute line.
- **`node.key`** (8 bytes, unique): FNV-1a of the owner's key (0 for none), the file's key (0 for none), the kind, the form and
  the name, and then the place: the number of nodes before it in the order of the facts that have the same of these (for a node
  with a file, the order of its `ord`; in a base run that is the order of `id`, and an edit gives the same keys). The key
  of the place `k` is the hash of the base and `k`; a node takes the first place whose key is free (it is a probe in the
  unique index, or in `Ctx.nkeys` while the base is written, so two nodes never have one key). The repository's key is that of kind 0, form 0, no owner, no file, no name.
  A node's key does not depend on its line, length, extra, or on any id, so two runs give the same keys, and a file
  added with a path that sorts before the others adds only its own rows (and the folders it is in, if new).
- **`node.ord`**: a file's is 0; a node with a file is 1 plus the number of nodes of its file before it in the order of the facts; any
  other node is 0. Questions order a file's nodes by `ord`. An edit writes a changed file's nodes in the order of the
  facts, so its `ord` is the order of the facts and not of `id`.
- **`file.digest`** (8 bytes): three states of the language's own facts of that file, mixed as `FNV(FNV(FNV(basis, nodes),
  fields), links)`: `nodes` takes each node of the file in `ord` order (its key, line, length and extra, when it has one);
  `fields` each field of its types in the order of their ids (the owner's key, name, type, line); `links` is a sum, mod
  2^64, over the rows of the file's links, and it does not depend on the order in which the links arrive. A row's item is
  `h + n * h2`, where `h` is an FNV of the source's key, the `seq`, the kind, the target's key (or the hash of an outside
  name), the line, the rule's text (or the bound) and the facts beside, `h2` is a second FNV with another start (`BASIS2`,
  of the source's key and the `seq`), and `n` is the count, at most 65535. A row adds its item when it enters with one
  occurrence, and each equal link that raises its count adds `h2` once more, so no old row has to be read again. The file
  node itself is in `nodes`. Nothing is taken from an id, and `cross` is in no digest (its nodes and links are not the
  language's facts). **Facts beside a language's node** (`seq` -1, such as `needs` of a Blood function) add an FNV of the node's key, 7, the name and the value, started from `BASIS2`, to the state `links`; one beside a node without a file is in no digest, and then the whole graph.db is written (format 3). **A link whose source has no file** (a
  shared rule node, such as an endpoint) **is in the state of its target's file**: without that a link from such a
  node would be in no digest, and an edit could not see that it changed. A link with no file at either end is refused by an edit
  (the whole graph.db is written instead).
- **`cross` apart by number**: its links have `seq` from 1,000,000 (the same count of a link of a language
  is not raised by `cross`'s equal link, which is a row of its own), and its facts beside a node of a language have `seq`
  -2 (its own nodes' facts have -1). So `cross` is the rows with an id from 1,000,000,000 or a `seq` from 1,000,000, and its
  facts with -2.
- **`dst`**: above 0 is a node id; below 0 is minus the id of an `outside` row (a name outside the project, such as
  `ext:...` or `?name`). Outside ids start at 1, in order of first use.
- **`seq` of a link** is its place among the links of its source, counted from 0 in the order they were written (a language's
  links are below 1,000,000; `cross`'s from 1,000,000). Two links with the same source, kind and target have different `seq`
  when their facts beside differ; an equal one is the same row with `n` one higher (`n` is capped at 65535).
  This is not "0 for the first of each target": the primary key then also tells apart the facts of links of one source,
  which the task's wording left open.
- **`fact`**: a node's fact has `seq` -1 and `subject` the node id (-2 for a fact that `cross` puts on a node of a language).
  A link's fact has `subject` its source and `seq` the link's `seq`, so it joins to its link on `(src, seq)`.
- **Text**: a name, extra, key or value is stored as text when its bytes are UTF-8, else as a blob, so that the bytes are kept whole.
- **`file`**: one row for each file of the languages' `syntax.facts`, in the order of `langs` and of the records; `id`
  counts from 1. `frame` is the first 8 bytes of the hash of the file's frame in `syntax.index`, as an integer (0 when
  the index has none); an edit writes a file's imports and modules again when its frame changed. A file with no node in
  `lean.facts` (a manifest, such as Blood's `package.blood`) has `node` NULL and `digest` 0, as before. The order of a language's files is the order of their paths. `digest` is the file's digest (below), 0 for a file with no node. `node` is the id in `node` of the file's node, NULL when it has none.
  `names`, `names_len`, `tree` and `tree_len` are the place of its saved tree in that `syntax.facts` (the offset and length
  of its names, and of its tree), `tree_nodes` its number of tree nodes, `source` its source bytes; 0 when it has no tree.
  `folder` is "" at the top; `stem` is the name without its last ending, NULL when that is empty. A file's node is found by
  its path: the names of its owners joined by `/`, then its own name. The writer keeps the paths of the folders and files of
  the one language it writes, not of all languages at once.
- **`import`**: the modules a file imports, as written, in order (`seq` from 0): the second column of each `I` or `E` row,
  the first for Java. An empty one is not kept.
- **`module`**: each non-empty name or module column of an `I` or `E` row, once for each file that has it (so a local name is
  in it, too). The value follower asks the names of a language's modules from this table.
- **`meta`** (also `ids` and `search`: `ids` is `new` after `stage-db-base` (every node numbered anew) and `kept` after
  `stage-db-edit`; `search` is the search format and the pack, which the search step reads): `format` (`graph.db 4`); `rules` (the rule texts joined by newlines: the rule of code 16 is the first, code 17
  the second, and so on); `langs` (the languages in their order, separated by a space: written by `stage-db-base`, read by
  `stage-db-cross` and by an edit's checks). No part keeps the node ids of its nodes any more: a
  node of another language is found by its `node.key` (unique index), and `cross` takes the keys of a language from its
  `lean.facts`. The search step reads `ids` and `search` (below); nothing else is read from `meta`.
- **Indexes.** All are made by the base step, after the languages' rows; until then `put_node` looks into `Ctx.nkeys`
  for a free key, so that a clash is seen while the nodes are written. `node_name` finds a node by name; `node_owner` the members of a type or file;
  `node_file` the nodes of a file in `ord` order; `field_owner` the fields of a type; `link_back` the incoming links of a node
  of one kind; `link_cross` the links of `cross`; `file_path` the file at a path; `file_folder` the files of a folder;
  `file_stem` the files of a name without its ending; `file_lang` the files of a language; `file_of_node` the file of a node.

**How it is written.** Two steps, each a process of its own, around the graph (`lean_index.blood`):
1. `stage-db-base <dir> <langs>` runs before CDK and the needs. It makes `graph.db.part` beside `graph.db` (no journal, no
   syncing), with the schema, then the rows of each language's `lean.facts` in the order of `langs`, each language as one
   transaction, then its file, import and module rows from its `syntax.facts` (mapped, read record by record), the state,
   and all the indexes. The part stays open (`close_keep`). The old `graph.db` is not touched: it stays readable, and it
   stays until the rename. Its record (below) is removed first.
2. `stage-db-cross <dir>` runs after the build. It adds `cross/lean.facts`' rows, then the state, and leaves the part open
   (`close_keep`). It makes no index.
3. `stage-db-search <root> <dir>` adds the search tables below to the part, in one transaction (the rows of
   the files that changed only, when the ids are kept; see "The search tables"). A hidden fourth
   argument names a blind file of entity numbers (measuring only). Then
   `stage-db-finish <dir>` ends the file: `PRAGMA quick_check` on a new connection, and the rename of the part over
   `graph.db`. It refuses to run when there is no part, so an empty file is never renamed over the graph.

A step that fails removes the part and says why; the old `graph.db` is left as it was. A run that stops after step 1 leaves
the old `graph.db` readable and unchanged, and its record gone, so the next `grafel index` writes it again.

**What the writer relies on.** In each language's `lean.facts` every `N` and `F` record comes before the first `L` (no link is before a node or
a field), and there is no `P` or `R` record: a `P` is only in `cross`. The links of one source are one run in most cases, but not always:
a Java class with a supertype and a field whose initializer calls is written as its supertypes first, then the calls of its methods,
then the calls of its field initializers, so it comes back after the other sources. A source that comes back is written through the
database as before (its count is raised in the file, not written again), and the digest does not need its old rows, because the link
digest is a sum over rows (above). No record of a language refers to another part or to `cross` (the non-cross form has no part field),
and every source and target is a local node below the node count, or an outside name. The nodes and fields come first in every language,
so a node's key is known when it is read, and the keys of the targets are known when a link is.

**How it is edited.** It takes the place of `stage-db-base` when a `graph.db` is there
(`lean_index.blood` decides: when the file cannot be edited it says why on one line and runs `stage-db-base`). The part is a copy
of `graph.db` (`copy_file`: a clone on macOS and Linux file systems, a byte copy elsewhere); `graph.db` is not touched until
`stage-db-cross` renames the part. For each language, first a pass over `lean.facts` computes the key and digest of every node and
file, writing nothing (`plan_lang`); a file whose digest differs (or that is new or gone) is changed. Then the rows of those files
go (their nodes, fields, links and facts, the links from shared rule nodes into them, and their file rows, imports and modules
where they changed). The ids of the nodes of the changed files are read by key (`node.key`, unique index) before any of them is
removed, and the others only when a row names them; a language that did not change is not read. The folders a file left and
the shared nodes no plan gives are removed. A folder belongs to everything that has something in it: an edit takes it away
only when no node of a language or of `cross` is in it any more, and takes the folder already there when a changed file needs
one that `cross` made. `cross` is removed first and written again by `stage-db-cross`; a folder stays until the new `cross`
rows are written, and is removed then if no node is in it any more. An edit is refused, and `stage-db-base`
runs, when a link has no file at either end, when more than a quarter of the files changed, when `graph.db` has no `frame`
column, when a removed node is still the target of a link, or when a node's key is already taken. A refusal names the reason.
**Shared rule nodes** have the line, length and extra of their first record, in the order of the languages, as a base run gives
them (the edit sets them again for each shared node of the plans).

**Shared nodes and languages that are not planned**. A language whose lean.facts and syntax.facts the record holds is not planned. When a planned language gives a shared node that a skipped one uses too, the one that comes first in the order of the languages gives the values. Only when a planned language that came first does not give it any more is the edit started again, once, with every language planned (`grafel: graph.db: every language planned: ...`). It is no reason for a whole write.

**Damage and the stamp.** A damaged graph.db must never answer, and the next index must write it
whole. Three rules, all in `src/store/db_*.blood` (`question_check`, `old_damage`, `release`) and `libs/bloody-sqlite/db.blood` (`Db.finish`):
- **Is this file the one we wrote?** `graph.db.record` holds the stamp of graph.db, written right after the rename. A question
  (`grafel search`, `grafel search-batch`) and an edit compare that stamp with the file's now (`grafel.facts.db_stamp_recorded`, one `stat`, no
  racy window: a change after the record shows in the stamp). The same stamp: no check at all. Another stamp, or no record: then
  `quick_check`, once. A good file goes on (a reader may come between the rename and the record); a bad one makes a question refuse
  (`graph.db is damaged (<SQLite's text>), so it gives no answer`, code 1009) and an index write the whole file (`whole, not edited:
  graph.db is damaged: ...`). A file that cannot be opened is a bad one, too: SQLite reads the schema when it opens it.
- **The finish after an edit makes no `quick_check`** (`Db.finish`): a part whose `meta` says `ids` = `kept` is renamed as it is; a
  part of a full write (`ids` = `new`) is checked whole, as before. The old file was checked when it was written, and an edit writes
  only its own rows.
- **Cleanup of a statement** on the error path (`release`) ignores the failure of `finalize`. SQLite repeats the error of the statement
  in `finalize`; as a `defer ... .finalize()?` it escaped the `try` of the caller and ended the run with that error, with no word about
  the graph (found in part 6: a cut graph.db ended every index).

**The search tables.** Beside the
search files, which only `grafel search-index` writes now (`search.vec`; `grafel index` does not write them):
```sql
create table word(w text primary key, hits blob) without rowid;
create table searched(file int primary key, path text, content blob, nodes blob, toks blob, sig int, rows int, tokens int);
create table vec(file int primary key, nodes blob, sizes blob, vals blob);   -- only with a word-vector pack
```
- **`word`**: one row for each stemmed word that is in at least one searched node. `hits` is, for each node with the word,
  in the order of node id, the difference to the node id before (the first from 0) and how often the search counts the word in
  that node, both as uvarint. A word that is in no node has no row. The number of pairs is the word's df; the count is its term
  frequency in that node (the name counts 3 times, as the words of a node are counted by `index_word`).
- **Groups.** A row group is one file (its `searched` row has the file's id), or group 0: the nodes with no file of their own
  and all of `cross`'s nodes (`searched.file` 0, `path` ""). Each `searched` row has the file's path, the sha256 of its
  content as `syntax.index` has it (empty for a file with no index entry, such as a manifest), `nodes` (the node ids of the
  group, u32 each, little-endian: what the next run deletes), `toks` (the number of words of each node, u32 each, in the same
  order as `nodes`), `sig` (a digest of the nodes' shown names and lines; the ids are compared as they are, not in the digest),
  and `rows` and `tokens` (the group's nodes and the words of them: the totals below). A node with no words has its row, with 0
  tokens; it counts in `rows` and gives no hit to any word.
- **`searched`**: one row for each file of the `file` table, and the group 0 row. A row of a file that a run did not write
  again is kept from the run before.
- **`vec`** (only with a pack): one row for each group (file 0 for group 0), with the vectors of its nodes: `nodes` the node
  ids (u32 each), `sizes` the sums of squares (u64 each), `vals` the signed bytes, one vector of the pack's dimensions for
  each node. As `search.vec`.
- **How it is written.** `stage-db-search <root> <dir>` takes the part that `stage-db-cross` or `stage-db-edit`
  left (`graph.db.part`), or, when there is none, a copy of `graph.db` (`Db.open_part_copy`), which lean_index.blood makes
  when only the sources changed (see below). It writes the whole tables when the part's `meta` says its ids are new (`ids` =
  `new`, written by `stage-db-base`; `stage-db-edit` writes `kept`), when the `search` row of `meta` (the format and the pack:
  `4 <pack>`) differs, when a table lacks a column, or for a blind run. An old graph.db with the earlier search tables has
  another format and is written whole, its old table dropped. Otherwise, in three passes, in one transaction:
  1. every file, in the order of its path, is compared with its `searched` row: the same path, content hash and node ids
     (`nodes`) and the same `sig` mean unchanged. Its id is kept;
  2. the rows of every group that is not kept are deleted, before any row is written (a node id one group had may be the
     id of a node of another): its `vec` row and its `searched` row; the node ids in its `nodes` are the removed nodes,
     and group 0 is always among them, which is how `cross`'s rows (new ids at each run) are replaced;
  3. the changed files are read and written, in order of their path, then group 0. Their word postings go into a sorter
     with a fixed buffer (`grafel.sorter`); the runs it writes are merged into the `word` table after all groups are
     written. For an edit the old `word` rows are read once in key order and merged with the new postings: the hits of the
     removed nodes go, the new hits enter, and only a row that differs is written; a row without hits is deleted. The
     whole tables write each word row from the merged postings; there is no second file and no generation. A run stopped
     part way leaves the one transaction uncommitted, as before.
- **Where the texts come from.** Search takes the signature, the comment and the body words of a node from `syntax.text`
  (see that section): the sources are not opened when every node's line is in it. The words are those of `entity_text`, put
  together by `entity_text_of` (`src/store/search_build.blood`), with the body words counted once each after the comment; the
  tables written from the texts are the same rows as those written from the sources (`db-check.py --same`, in
  `tools/accept-moved.sh` and `tools/accept-edit.sh`). A file's text is used only when its hash in `syntax.index` is the one
  the text was made from.
- **Ranking.** Words: BM25, then the file's path and the node's `ord`; a larger score is better. The score is worked out in
  Blood (`src/store/db_search.blood`): the term and length parts of `bm25()` with k1 1.2, b 0.75, and the idf
  `ln(1 + (N - df + 0.5) / (df + 0.5))` with no lower limit. **N and the average length are the totals of `searched` (the sums
  of `rows` and `tokens`).** `df` is the number of hits in the word's row; the term frequency of a node is its count there; the
  length of a node is its entry in `toks`. Meaning: the same dot products as `search.vec`, ties to the smaller id.
  `grafel search` scores nodes: the BM25 score over the question's words (each once, stop words out),
  times the part of the question's words the node has; 0.3 when the node is in a test, mock, fixture or test harness
  (unless the question asks for tests); 0.3 for a function of at most four lines with no outgoing link (a getter or
  setter). The 400 best lift the nodes that link to them (calls 1, 5, 7, 9, 10, 11, 12, 13, 14, 15, 16, 17, 22, at most
  40 for each target): a caller j adds 0.5 of the three largest of `s(target) / (1 + ln(1 + links into target))`, and
  needs no word of the question itself. The best node of each file comes first, by score and then by the smaller id, at
  most twenty.
- **Answers.** `grafel search` and `grafel search-batch` answer from these tables when they are there. `grafel search` prints
  at most twenty entities for a question in words, grouped by folder as before; the first eight have their connections, the
  others one line each. Each entity is its name, kind and file:line, with at most three lines under it for the links that
  cross systems first and then its callers and callees in project code (the words are the one table in
  `src/questions/words.blood`); one hit may show up to ten lines. Exact names of question words written as names (a capital
  inside, `_`, `-`, `.`, `/` or a digit in a word of more than three letters; or a one-word question) come first, at most three. Tests come last and only appear
  when the question has the word `test`. Neighbours whose files share a folder at least three parts deep stand under a line
  with that folder, and their paths are written from there. The last line is `more: grafel flow NAME` and/or
  `grafel impact NAME`; no hit is `nothing found for ...; try one name with find`. The answer stays under 12,000 characters
  with the code of the best three, chosen from the new order.
  `grafel search-batch` prints numbers: a node's id less one (a `cross` node: after the languages' count). Those are a fresh
  graph's numbers, and not after an edit: read them with that in mind.
- **The finish.** `stage-db-finish` checks the whole file (`PRAGMA quick_check`, on a new connection) before the
  rename. The whole check is the only one that finds the page accounting of the file; the per-table checks do not see it,
  and a read of the tables sees their rows but not the accounting of the file. So it stays whole.
- `GRAFEL_SEARCH_FILES=1` answers from `search.vec` instead (for the comparison; it exists only after
  `grafel search-index`). The blind file of the question sets is the hidden argument above, not an environment variable.
- The `graph.db` record also names the search format and the word-vector pack (`GRAFEL_VECTORS`), so that another pack or
  another format makes another `graph.db`.

**The record of graph.db** (`graph.db.record`, written after the rename, removed when the base step starts): the format
`graph.db 4`, the languages and the word-vector pack (`grafel.facts.db_made_from`), then the stamps (size, times, inode, device) of
`graph.db`, of each language's `lean.facts` and `syntax.facts`, and of `cross/lean.facts`, and the hash of all that. `syntax.index` is not named: it holds each source's content
digest, so it changes with any edit, a comment too; its frame hashes are a function of `syntax.facts`, which is named. A run whose graph is up to date and whose record is current does no
database step and prints `graph: up to date`, unless a source changed that no fact shows (a comment): then the search
tables alone are renewed, on a copy of graph.db, and it prints `graph: search tables renewed`. The test is the content hashes
of each language's `syntax.index` against the `searched` rows (`grafel.search.search_stale`). Lean facts that are up to date with a missing or stale `graph.db` run the
database steps only.

**Numbering and dedupe:** a folder or file with the same owner and name as an earlier one is that node
(its id is reused, and its later facts go to it); a shared rule node (no owner and no file) is one node for all parts;
a link equal to an earlier one in source, kind, target and facts counts one more occurrence, and keeps the line and bound
of the first. The rule codes are assigned in the order the parts first use them.

The environment variables `GRAFEL_DB_CACHE_MB` and `GRAFEL_DB_PAGE_KB` change the page cache and the page size, for the measurements
only. The part `graph.db.part` is also what the calls ask.

## Readers beside one writer, and runs killed
- **Readers.** A question opens `graph.db` read only (`Db.open_read`). The writer changes the name only at the end (the rename of
  `graph.db.part` over it, or the edit's part), so a question sees the last whole state or the new one, never a mixture. A file
  that a reader has open keeps its state until the reader closes it. The hidden question `grafel db-probe callers <dir> <name> [lang]`
  asks graph.db through `grafel.ask`: the `path:line` of each caller of the nodes named `<name>`, sorted; it refuses a damaged file
  as `grafel search` does.
- **A run killed at any moment:** after each, a question answers the last whole state (none, after an emptied folder), or the new
  one; the next `grafel index` ends well; no `graph.db.part` and no other file is left behind; no process of the group is left.
- **Failures name where they happened.** A write that fails names its file when the writer has the name (the
  `publish` of the stage files does). The writes of a whole file (`write_all`) keep no name, so the message names the command: the
  folder of `grafel index` (`grafel: <folder>: No space left on device`), or the stage that failed (`grafel: java: File too large`).
  The old state stays; the exit code is 1.

## Questions from graph.db
Every question of the graph reads `graph.db`, read only, in one transaction per question (`grafel serve` opens it for each
request, so a file that a later index replaced is read by the next one). `grafel index <lang>` (the old form) removes `graph.db`
and its record.

| Question | Read by |
|---|---|
| `find`, `callers`, `callees` | `grafel.db_read`, by the indexes on names and links |
| `search` | the search tables |
| `cycles`, `modules` | `grafel.db_read.load`: one question for the nodes, one for the links |
| `flow-from` | `grafel.flows.from_db` (`src/questions/flow_from_db.blood`): asks for the links of each node the walk reaches |
| `flows`, `communities-in`, `stages`, `bench` | `grafel.db_read.snapshot` into `grafel.graph.Mem` (`src/store/mem_graph.blood`), behind the same `grafel.graph.Graph` as the old form |

In `callers` and `callees`, sure calls come first, then possible calls (`MAY_CALL`) marked `   may call`; a caller that is also a sure caller is one line without the mark. `callers` of a class or component also shows who `CREATES` it (`   creates`) and the route with `ROUTES_TO`. A file node prints its base name and its path once. `flow` and `impact` go on through both kinds; a possible call is marked at its own line (`may call`, `may be called by`), not at what follows it; an interface with one implementation goes on without a mark, and `impact` of a class or component also follows `ROUTES_TO` and callers of its constructors.

**Order.** Entity numbers in memory are places: the path of the node's file, then `node.ord`; nodes with no file last, by
kind, name and id. Answers are listed in that order, and every tie an algorithm broke by number or identity is broken by it.
Numbers that are printed (cycles, flows, `communities-in --members`, `search-batch`) are those the graph gives: a language
node's id less one, a `cross` node's after the largest language id. They are a fresh index's numbers, not stable after edits.
**Main chain of a flow** (graph.db only): the longest path of its tree, as the tree is built with its limits and its rule
for cycles; among equally long ones the first by path, then place. So whether a flow is listed does not depend on the order
of the children. The limits (200 entries, 300 flows, 4 branches, 50 nodes) still cut by order: entries of equal score are taken in place order.

**After a run** that wrote graph.db's graph, `grafel index` prints `graph: N nodes, F fields, L links, I between nodes,
X facts beside`: the rows of `node`, `field`, `link`, the links with a node as target, and `fact`.

## Same bytes, and what an edit runs
- **Publish.** A file of `grafel index` that a record or a later step reads is written to `<name>.tmp` and put in place by
  `grafel.facts.publish` (`write_publish` writes and publishes): when the file already has the same bytes, the `.tmp` is removed and
  the file keeps its old stamp, so the records that name it still hold; otherwise the `.tmp` is renamed over it. The bytes are
  compared by size first and then in pieces of one megabyte, so neither file is held whole. The files that use it:
  `<lang>/syntax.facts`, `<lang>/syntax.index`, `<lang>/syntax.extra` and `<lang>/extra.inputs` (TypeScript with CDK),
  `<lang>/lean.facts` (every language), `<lang>/src.path` (every language), `cross/cdk/*`, `cross/docs/*`, `cross/needs/*` and
  `cross/lean.facts`, `cross/open.txt`, `cross/inputs`. Not used for the twelve graph files (they are built again when the
  graph's inputs changed), `graph.db` (its own edit) and `search.vec` (their records follow).
- **Units and their records.** A unit that runs when its inputs are the same wastes time, so each one has a record whose identity
  names its inputs (a list that changes gives another record, not a shifted one), and when the record holds the unit is kept and
  says again what it said (`said` file): `<lang>/resolve.record` (linking; inputs `syntax.facts`, `syntax.extra`,
  `src.path` and the input files of its language from `rules/inputs.json`; outputs `lean.facts`, `resolve.said`); `cross/cdk/unit.record` (inputs as above, plus the files of `cross/cdk/inputs`; output
  `entities.facts`, `links.facts`, `inputs`, `said.txt`); `cross/docs/unit.record`;
  `cross/needs/unit.record` (`rules/needs/http.json`, `rules/needs/queues.json`, `rules/needs/offers.json`, `rules/calls/aws.json`, the languages' `syntax.facts` and `lean.facts`);
  `cross/join.record` (the units' outputs, every `<lang>/lean.facts`).
- **Search.** The search reads the sources (the words of graph.db's search tables), so it depends on each language's `syntax.index`.
  `search.db.record` names graph.db and those files for the search tables of graph.db; `all.record` names them for `search.vec`.
  When the graph is up to date and only these changed, `stage-db-part` makes
  `graph.db.part` as a copy and `stage-db-search` and `stage-db-finish` run; then `graph.db.record` is written again.
- **Edit planning.** The edit of graph.db plans only the languages whose `lean.facts` is unchanged according to the record
  of graph.db (the same stamp, and both times older than that record by 2 s); the others keep their rows and their part.
  A shared rule node that a changed language would give a new line, length or extra, and that an unchanged language also
  links to, makes the edit refuse (the whole graph.db is written). A shared node that no changed plan gives but an unchanged
  language links to is kept.
- **Algorithms.** `grafel index` no longer runs them and writes no `communities.txt`, `flows.txt`, `cycles.txt` or
  `modules.txt`. `grafel flows`, `grafel cycles` and `grafel modules` compute from `graph.db` when asked; `grafel algo` and `grafel partition` read
  only the old graph files. `grafel communities`, `community`, `important` and `flow` make the analysis when `analysis.*` is missing or does not match
  the graph, and keep it. They need the old graph files (`entities.dat` and the rest), so on a folder with `graph.db` they answer with a
  message that says so.



## The inputs table (`rules/inputs.json`)

A JSON list of objects, each with `language` and optional `names` and `endings`. A file matches an entry when its base name matches a name (`*` matches any text) or its path ends with an ending. Matching files of a language that has sources in the repository are listed from the file list of the run, except under `node_modules` or `vendor`, and recorded as kind 2 in the language's run record (stamp and sha256). They are inputs of that language's `resolve` unit and, through `cross/needs.table.record`, of `needs`. A missing language reads none of its files.

## Rule tables (`rules/<language>/*.json`)
The build also writes `rules/.written`: one path per line, relative to `rules/` and sorted, for every table it wrote. At the next build it removes the paths of the old list that it does not write now, then writes the new list. Without an old list nothing is removed; a path that leads out of `rules/`, a folder and a file already gone are left alone. An installed copy has no `.written`.

A rule table is a JSON array of rules, read by `src/core/rules.blood` and applied by `src/link/rules.blood` to node numbers for every language. Each rule has `id`, `on` (`class`, `method`, `field`, `call`, `query`, `config` or `literal`), and its `emit` entries (entities with `in`/`out`, or `fact` and `value`). A query rule (`on: query`, with `query: jpql` or `query: sql`, `annotations`, and vars `name` and `text`) names a query in an annotation; the linker collects its name and text once before the calls, without emitting to the graph. An annotation rule has `annotations`, optional `class_any` and `class_none`, and `vars`. A rule may give `from` (a list of modules, with `annotations`): an annotation of the rule counts only when the file imports it as `module.Name` or imports `module.*`; the other annotations of that rule are dropped for that file. A path var that finds no annotation argument at all stays empty (no `/`), so the rule emits nothing. A call rule has `type` and `method` (or `methods`), or `repositories` and `writes`; a rule with only `method` or `methods` matches any receiver. A call rule with `names_class` (decorator names on a class) matches a call whose first argument is a literal text that begins with a capital letter, has no blank and is the name of a class of the program with one of those decorators; its emit `{link: CREATES}` links the caller to the class. Two classes of that name: the one whose file shares the longest folder path with the caller wins, and a tie gives nothing. A call rule with `opens_class: N` (a whole number, arguments counted from 0) matches a call whose argument N is a class literal naming a class of the program, and its emit `{link: CREATES}` links the caller to that class; a class outside the program gives no link. On Java, `method: new` matches an object creation of `type`. A config rule has `names`, `task_key`, `schedule_key` and `topic`.
A literal rule (`on: literal`, Python and TypeScript) has `keys`, `field` and `modules`, and its emit template uses `{value}`. The rule holds in a project where at least one file imports one of `modules` (or a module below one of them); the file that holds the literal needs no such import. A pair whose key is one of `keys` gives the text of its value, or, when the value is a literal object or dict, the text of its first field among `field`; a literal text and a constant of a module (also an imported one) count, while an unknown value gives no link. A key that is no stage key gives nothing by itself. One function gets one link for the same collection and kind, at the first line. On Python it reads every dict literal in a function body (in a return, a call argument, an assignment, a list or a nested dict) and every module-level field literal, giving the link from that function, or from the file for a module field, at the line of the literal's statement, and a parameter gives no link. On TypeScript it reads object literals in a function or arrow body (in a return, a call argument, an assignment, a list, a spread, a conditional branch or a nested object), a local object a stage key names, and module constants, giving the link from that function, or from the file for a module constant, at the line of the object literal. A constant of the module or an imported file counts. A parameter used as the value, or a member of it (`args.from`, also after destructuring into a local), is handed on as a pair: which parameter and which member (none for the parameter itself). A helper call passes on that pair through calls of other helpers, three deep at most. At the call the argument is an object with that member, a constant object, or a call of a project function that returns an object whose member is a text or one of its own parameters; the member of a call is followed three deep, and a spread keeps only the fields written beside it. An unknown member, a method of another class and a builder method that only hands on its arguments give no link.

A var reads one annotation argument with `args`, or a type with `take: type` and `param` (annotation) or `arg` (call). On C#, `type_arg: N` beside `arg` reads the Nth type argument of the call when it has one (counted from 0), and falls back to the type of `arg` when it has none; a type parameter reads as no type. For annotations and calls, `take: string` reads constant string values of an argument (a literal or a known constant, also one imported from a project file), and `take: name` reads a worked-out name (a string, a declared or imported identifier, or an attribute of one); an annotation var without `take` reads a constant string. For annotations and calls, `take: sql_reads` and `take: sql_writes` read the SQL texts of an argument (`args` of an annotation, such as `value` of `@Query`, or `arg` of a call) and give the tables they read or write, without their schema; no table makes no link and adds nothing to `unresolved`. `take: jpql_reads` and `take: jpql_writes` do the same for JPQL texts, then give the table of each entity class whose simple name the text names (case-sensitive), through the file's import or package when two entity classes share that name; no such class gives nothing. For calls, `take: named_reads` and `take: named_writes` read a query name from an argument and give the tables of the collected query of that name, read or written: a SQL query's tables as SQL, a JPQL query's through its entity classes in the file that declared it. A name at two declarations is taken only from the one whose class simple name starts the query name; a name that no annotation declares adds one to `unresolved`. C# reads the arguments of a call only when a call rule knows its method name; its constant strings are literals, `const` fields and locals, and an interpolated string keeps a literal table when only its schema is a hole (`$"select * from {schema}.claim"` reads `claim`, while `$"select * from {table}"` reads nothing). Go reads a call's arguments only when a call rule knows its method name; its constant strings are literals, package constants from any file of the package, locals and concatenations, and `fmt.Sprintf` treats a format verb as a hole (`"select * from " + schema + ".claim"` and `fmt.Sprintf("select * from %s.claim", schema)` read `claim`, while `"select * from " + table` reads nothing; a local that is later appended to still gives its first text). Java reads a call's arguments only when a call rule knows its method name; when a rule with `take: sql_reads` or `take: sql_writes` asks, it builds the argument's text from literals, fields and locals, `+=`, `StringBuilder` appends and project methods of the class or of another project class (both branches of an `if` in written order, unknown pieces as the word `?`, no text from a cycle, at most 8 methods deep, the text before `replace`, cut at 64 KB); otherwise its constant strings are literals, fields and concatenations, a text block is a literal, and a text built from an unknown part reads nothing. An argument or annotation value that cannot be worked out makes no link and adds one to `unresolved`. For calls, `keyword` names a keyword argument to read the same way, and when the var also has `arg` it uses the keyword when present and that positional argument otherwise. `receiver: true` reads the call's receiver (`take: name`, the written name, or `take: receiver_topic`, the topic an annotation rule gave the receiver function, or `take: receiver_datastore`, the datastore name the receiver expression stands for). Python fills a receiver datastore when the receiver's library type matches the rule's `receiver_types`: a client's or database's subscript, a database's attribute, or a project call that hands out the collection or database, following parameters, constants, imports and helper calls to three deep. TypeScript fills it for a `collection` call on a database library type, taking the collection name from its first argument, literal or constant (also imported), or from a parameter of the function the call is in; a project call that hands out a collection follows return expressions, parameters, constants and imports to three deep, and a helper that calls a collection method on a parameter reads or writes the collection of its caller's argument (a chain of such helpers to three deep). An object of the project with its own `collection` method gives none. A name that depends on a parameter of the caller with no argument at the call gives none. A project method that takes such a name and calls a collection method itself reads or writes the collection of its caller's argument; a chain of such methods is followed to three deep. `optional: true` lets a var be empty. A call rule may use `methods` (an array) instead of `method`; without `type` and `repositories` it matches a call by method name alone. `receiver_types` keeps a call rule to calls whose receiver type matches one of its patterns (`*` matches any text). `receiver_topic: true` keeps a call rule only when the receiver function has a subscribed topic, and `handler_arg` makes the link source the function named by that positional argument instead of the caller. `default` is its fallback; `enum` reads the last name of an enum; `self` gives the type or method name. `parts` reads arguments from the note, its own annotations, or the class's annotations. `join: path` joins path pieces; `join: "<sep>"` joins several values of one var with `<sep>`. `lower: true` lower-cases the value. A flag (`when`, `flag`, `if` or `add`: an object with `arg`, optional `value` default `true`, and `text`) adds `text` when that annotation argument has the value; a missing argument counts as `false`. `inherit: methods` on a class rule copies its facts to methods that have none of their own. `implements` next to `class_any` matches a class with one of those supertypes (on a Java rule on a field, the field's declared type; a constructor parameter with the annotation counts as a field of its type; only a triggered field rule with `implements` reads that type, and a field or constructor parameter whose annotation triggers such a rule but whose type matches none emits no link and adds one to `unresolved`), `class_ends` matches a class whose name ends in one of those words, and `method_name` names the method (a string or an array of strings) for a rule without annotations. `take: receiver_type_last` is the last part of the receiver's library type with its first letter large, `@prisma/client.PrismaClient.orderItem` gives `OrderItem`; the rule's `receiver_types` pick that type.

**Entity tables** (`support/jvm/aws-dynamodb-mapper/rules.yaml`): a class rule with no `class_any` whose `table` var reads an argument of its annotation (`args: [tableName]`) names the table of that class; a class with no such annotation has its superclass's table. `take: named_reads` and `named_writes` name a table by a query name, else by the class the argument names (`X.class`, the element of a `List<X>`, or the argument's type). Java only. The name is not a query name when no query has it, so an unknown class gives nothing.

**Android Realm** (`support/jvm/android/realm/`): a class that extends `io.realm.RealmObject`, or has `@RealmClass` and implements `io.realm.RealmModel`, maps to the shared table `realm:<Class>` (`realm-object-table`, `realm-model-table`). `Realm.where(X.class)` reads the table of a model named by a class literal (`realm-query-read`); `copyToRealm`, `copyToRealmOrUpdate`, `insert`, `insertOrUpdate`, `createObject(X.class)` and `delete(X.class)` write the table of their argument or its element type (`realm-realm-writes`); `RealmObject.deleteFromRealm` and `RealmResults`/`RealmList.deleteAllFromRealm` write the table of their receiver's model (`realm-object-delete`, `realm-result-delete`). Java applies a class rule with no annotations but `implements` to class nodes as well. The library table gives `where` a `RealmQuery<$T>` with `$T` from its argument (also `X.class`), `findAll` a `RealmResults<$T>`, `findFirst` a `$T` (both from the receiver's type argument), and `executeTransaction`'s callback a `Realm`. Java fills `receiver_datastore` with the mapped table of the receiver's project type, also through one library type argument. A method of an anonymous class that implements a library type with that method is a function of the enclosing named type, so writes inside an anonymous `Realm.Transaction.execute` start there.

TypeScript reads a call's arguments only when a call rule knows its method name. Its constant strings are literals, module constants, locals and values imported from another project file. A project method that hands one of its own parameters on unchanged as the SQL argument of a call that a rule with `take: sql_reads` or `take: sql_writes` knows is a wrapper: calls of that method read the SQL text from the caller's matching argument, also when the wrapper puts text around it in a template or concatenation. A wrapper chain is followed to three deep; the receiver's type picks the method, and an argument whose text is not known makes no link. A project method that calls a method of a rule with `repositories` (reads or writes) on one of its own parameters is a repository wrapper: calls of that method read or write the table of the caller's argument's type, so a `Model<NoteDocument>` or `Repository<Order>` gives its collection or table, while `Model<unknown>` gives nothing. A chain of such methods, also through methods of a class, is followed to three deep; the files are read a second time only when a rule with `repositories` has its library imported. A wrapper whose own parameter has a model gets its own link as well.

**Repository methods** (`repositories`, `writes`, `neither`): a method of a repository type is a READS, or a WRITES when its name begins with a `writes` word. `neither` names whole method names that touch no table (TypeORM's `create` and `merge` only make an object in memory, so they give nothing); `createQueryBuilder` stays out of it because its chain reads. A name in both `writes` and `neither` refuses the rule. A key in `repositories` that contains a dot is a full library type name and matches only that type; a plain key matches a type whose last part is that name. Spring Data and Java do not use `neither`.

**Table names** (`src/link/table_name.blood`): a table name written with the quotes of SQL (`x`, "x" or [x]) is the name without them, as SQL texts give it. Each dotted part is taken alone, so `dw`.`claim` is dw.claim; a part with one quote only stays as written. Emits of kind `SCOPE.Datastore`, Java `@Table` names and Python table literals all use this.

**Library tables** (`rules/<language>/library.json`, written by the build from `library.yaml` in support/) map a library type name to its `params`, `extends` and `methods`. `methods` maps a member name to its result type as text (`$T` is the first argument type, `$R` its awaited type, `$1` the second). A method named `.*` gives the result type of any other attribute of the value, in Python. A type may also have `members` in `library.yaml`, a map from a member name to the word `functions`: that member is not called, and it holds the functions of the value itself. The build writes each such member into `methods` as `@member/<name>`. A member whose value is a type text (`members: {manager: typeorm.EntityManager}`) holds that type, written as in `methods`; a member of a type that this one `extends` is found too, and a call of the member (`runner.manager()`) gives no type from it. In TypeScript, a call of a function on that member links to the function of that name on the value, for example `themeSlice.actions.switchTheme(...)` and a destructured `switchTheme` both link to `themeSlice.switchTheme`. A type with `member_types: true` gives each member whose name does not begin with `$` the library type `<type>.<member>` (Prisma: `this.prisma.orderItem` is `@prisma/client.PrismaClient.orderItem`), so that a rule can name the model a call works on through `receiver_types`.
**Prisma transactions and raw SQL** (`support/typescript/data/prisma/`): the callback of `$transaction` gets the client, as `@prisma/client.PrismaClient`, and a parameter typed `Prisma.TransactionClient` is `@prisma/client.Prisma.TransactionClient`, which extends the client; its models are named like the client's, so the model rules read both. `$queryRaw` and `$queryRawUnsafe` read, and `$executeRaw` and `$executeRawUnsafe` write, the tables their SQL names (`TypeScript` `sql_text`). A part of the SQL that is a substitution is a placeholder, so the tables around it are still found; `Prisma.sql` and `sql` tags give the text they wrap. A client kept in a global (`global.prisma ?? make()`, `globalThis.prisma || new PrismaClient()`, also `new PrismaClient().$extends(..)`) has the type of the known side of `??`/`||`; a function that returns `new PrismaClient()` gives that type, a written cast such as `(global.prisma as PrismaClient)` gives its type, and two known different sides give none.

**Model tables** (`src/languages/typescript/model_tables.blood`): a call rule with an emit `{fact: model_table, ...}` asks for a model, and the datastore it emits gets the table of that model from a schema file ending `.prisma`. The nearest schema at or above the calling file that has the model counts, looking in each folder and in its `prisma/` folder; two at the same place give the first by path name. A model's table is the string of its `@@map("...")` in its `model Name { ... }` block, else its name; text in comments is not read. When no schema has the model, its name stays. Schemas are read only when such a rule matches a call.


**State tables** (`support/typescript/web/redux-toolkit/rules.yaml`) use call facts in the rule table. `state-map` on a call whose imported library type is `type` and method is `method` says the object argument's key named by `value` (`reducer`) holds the map of state parts; `state-combine` says the positional argument named by `value` (`0`) holds a map of parts; `state-selector` says the positional argument named by `value` (`0`) is a selector function, whose first parameter's first member names the part (`state.theme.selected` names `theme`). Before the calls of TypeScript are linked, the linker reads every store map once: each part name is resolved through imports, default and named exports, member `.reducer`, variables and `combineReducers` to the module function node of its slice (the wrapper node `createSlice` gives). A part named by two store maps gives nothing, as does a part no store map names. Calls of a selector's library type are then linked with `READS` from the calling function to the slice node at the call's line; an inline arrow or a named selector function, also from another file, gives the same part. A selector whose body does not start with a member of its parameter gives nothing.

**Store tables** (`support/typescript/web/pinia/rules.yaml`) use call facts too. `store-define` marks the call that makes a store (`defineStore`): its wrapper value is a store node, and the functions of its options object or of the object its setup returns are that store's methods. A call on a store value (a variable, a call result, or a destructured member) links with `CALLS` to the method of that store when the wrapper returns it or has it, and gives nothing otherwise; two stores with the same id are told apart by the import of their wrappers. `store-refs` names the positional argument (`0`) of the call that reads a store's state (`storeToRefs`): a call on that argument's store gives `READS` from the calling function to the store node at the call's line.

**NgRx tables** (`support/typescript/web/ngrx/rules.yaml`) use call facts too. `ngrx-action` names the call that creates an action (`createAction`), `ngrx-effect` the call that makes an effect from a function (`createEffect`), `ngrx-of-type` the call that names actions an effect listens to (`ofType`), `ngrx-reducer` the call that makes a reducer (`createReducer`), `ngrx-on` the call that names actions a reducer listens to (`on`), and `ngrx-dispatch` the method of a store that dispatches an action (`dispatch`). An action is known by its place: a static field of a class whose value is the action call, or an exported constant whose value is the action call; creating actions with `createActionGroup`, aliases and variables give nothing. An effect field gets a function node named after its field, and its calls start there. Before the calls are linked, the linker collects for each action the effects whose `ofType` names it and the reducers whose `on` names it; each of the arguments of `ofType` and `on` is read as an action. A call of the store's `dispatch` whose action has listeners gets a `CALLS` link at the call's line from the function around it to each effect and reducer node. Calls of another library's `dispatch`, and action calls that are not dispatches, give no such link.

**Query key tables** (`support/typescript/web/tanstack-query/rules.yaml`) use call facts too. `query-hold` names the calls that hold a query with an options object whose `queryKey` is the key (`useQuery`, `useInfiniteQuery`), and `query-refresh` the client methods that refresh queries by key (`invalidateQueries`, `refetchQueries`). A key is an array of parts; a constant, a member of a constant object, a function of it that returns a key, and imports across files are followed, and a spread is opened into its parts. An expression that cannot be worked out is an unknown part; a spread that cannot be opened (a parameter, a library call) ends the known part of the key, and the parts after it and the number of parts are unknown. A key that is a condition `x ? A : B` stands for both keys. A refresh key meets a query when both first parts are known and its parts meet the beginning of the query's key (equal known parts, an unknown part meets any part, and an unknown tail of unknown length meets any continuation); with `exact: true` both keys must have the same, known number of parts. A refresh call with no key, a key whose first part is unknown, a query key whose first part is unknown, and a method of a project class give no link. Every matching query of the same workspace (the nearest folder with `package.json`) gives a `TRIGGERS` link at the refresh call's line from the function around that call to the function around the query.

**Route tables** (`rules/<language>/*.routes`) give addresses that stand in file and folder names. They are written by the build from `routes.yaml` in a folder of support/ (for example `support/typescript/web/nextjs/routes.yaml`): a map whose `output` line names the file, and whose other keys (`package`, optional `config`, optional `index`, `segments`, `routers`) give the JSON object. An unknown key stops the build with file and line. Each file is a JSON object with `package` (the dependency looked for in `dependencies` of a `package.json` at or above the route's folder), optional `config` (a file-name prefix looked for in the same folders, `next.config.` for example), optional `index` (the name of a folder's file, `index`), ordered `segments` and `routers`. A segment is `{prefix, suffix, replace}`: the first entry whose prefix and suffix wrap a folder or file name replaces it with `*`, `{name}` (the braces around the part inside), `:name` (a colon before the part inside), or nothing (when `replace` is empty); an unmatched name stays. A router is `{id, root, under, file, extensions, methods, default_export, verb, page, skip}`: a file with one of `extensions` below a folder named `root` is a route. A file whose name begins with an entry of `skip` makes no route. The root folder sits directly in a project folder (a folder holding `package.json` or a config file) or in its `src` folder, not simply any folder with that name on the path. With `file`, the file's name without its extension must equal it and the address is the folders between `root` and the file; without `file`, the file's name is the last address part and is dropped when it equals `index`, and the first folder below `root` must equal `under` when `under` is set. The address is `/` plus the processed parts joined by `/`. For `methods`, each exported name that is one of them makes an endpoint `http:<name>:<address>`. Names from `export *` count as exported by the file that passes them on, followed through chains until a cycle or depth 12; a name the file exports itself wins over one from `export *`. An `IMPLEMENTS` link comes from the function that export means (following re-exports and aliases); an export whose value is a call (a call, or a field of a call such as `export const { POST } = serve()`) makes the endpoint without a link, and a plain value makes none. With `default_export`, that exported name (for example `default`) makes an endpoint whose verb is `verb` (for example `ANY`), linked from the function it means. With `page: true` and `default_export`, that exported name makes a route node of kind 6 named by the address, at the line of the export (line 1 when there is none), and a `ROUTES_TO` link from it to the function the export means (following re-exports and aliases); no endpoint is made and `verb` is not needed. When there is no function for the default export, only the route is made. Nothing is made when neither the package nor a config file is at or above the route folder. These tables have the `.routes` ending, so the `.json` rule loader does not read them; `src/link/routes.blood` reads them.

The table also carries `packages` from the folder's `about.yaml` (the package plus its other packages): imports are taken as from the framework only from those packages. A `navigation` map, when present, names how the framework opens an address: `functions` are the imported functions whose result is a way to open one, `methods` are the members of that result that open one (none when it is itself called), `tags` are JSX element names, and `attribute` is the attribute of a tag that holds the address (default `to`); `key` is the key of an object argument (default `pathname`). Another library with the same names is not the framework: only an import from one of `packages` counts, and a function or tag of the project makes nothing.

A `.routes` table can also name routes written as objects (`support/typescript/web/react-router/routes.yaml` and `support/typescript/angular/routes.yaml`): it then has `package`, `keys` (a map from the roles `path`, `element`, `component`, `children`, `index` to the object's key names), optional `tag` (the JSX element name) and optional `lazy` (the object keys whose value loads a module or component), with no `config` or `routers`. In a project whose `package.json` depends on `package`, an object with a component key or a children key makes a route node of kind 6 named by its whole address and a `ROUTES_TO` link from it to each component function or class it names. Paths are joined to the parent's address, `*` keeps `*` at the root, an object without a path passes its parent's address to its children, `index` uses the parent's address, and a path constant is resolved as a constant string; an unknown constant makes nothing. Elements may be JSX elements, calls, member expressions or identifiers; a JSX wrapper element makes a link to its tag and to the components of its children, and a call makes a link to the function it resolves and to those of its arguments. A `tag` JSX element with those attributes makes the same route object, and its children may hold further `tag` elements. A lazy value is a function whose body is `import("...").then(m => m.Name)`; the import is followed to the exported class `Name`, and the value behind a name is resolved through `value_of.blood`. A class with `@NgModule` (or a file with `RouterModule.forChild`) is a module: its `imports` are followed through imported routing modules to each `RouterModule.forChild(routes)` call, and those routes are made under the object's address as their parent. The route node of a route of a lazy module has the file and line where that route's path is written, not the file of the route that loaded the module. All modules loaded by a route of the project are found before routes are written: when a module is loaded, its routes appear only under the loading addresses, and without a prefix only when no route loads that module. A module already being followed is not followed again. A route whose path is `**` or `*` does not hand its address down: its lazy module is not followed and its children are not visited, while a component on it still makes a `ROUTES_TO` link from the route node. When the loaded class is a component it makes a `ROUTES_TO` link from the route node; a lazy value that resolves to no class (such as `loadRemoteModule`) makes a route node with no link. An object with none of component, children and lazy (a redirect) makes no route. The route's line is the line of its object or opening tag, in the file where that object is written. When the facts do not hold an expression (it was cut, or there is no row for it), no route is made and the count of unresolved is one more.

TypeScript uses a table's `navigation` to link the function that opens an address to the route node of that address: a call through a variable holding the result of one of `functions` (the call itself, or one of `methods` on it), a call of one of `methods` on a value whose library type is one of `functions` from one of the table's packages, or a JSX tag of `tags`, takes its address from the first argument or its key `key` (from the address attribute of a tag). The address is a constant string or template, or an array of them whose first literal part begins with `/`; a dynamic array part is a `:x` part. An object argument with the key `relativeTo`, or an address that does not begin with `/`, makes no link. The comparison cuts a query or hash, drops parts in round brackets, turns `[x]` into `:x`, and an unknown template part fits only a `:x` part. Among matching route nodes of that table, the one with the most fixed parts wins; no match, a tie between different addresses, a number argument or a method not named makes no link. The link is `CALLS` from the function to the route node, at the line of the call or tag. An HTML template named by a component's `templateUrl` is also read for an attribute named by `attribute` (static or with `[ ]` binding); its address makes the same `CALLS` link from the component class to the route node.

**NestJS routes** (`support/typescript/nest/`): a controller's endpoints take the global prefix and URI versions of its project's `main.ts`, the `main.ts` below the nearest folder with a `package.json`. Only calls on the value that `NestFactory.create` gives count. `setGlobalPrefix` gives the prefix and its `exclude` paths (a string excludes every method; an object with `method: RequestMethod.<VERB>` excludes only that method; a trailing `*` or `(.*)` excludes everything below the path); an unknown prefix adds nothing. `enableVersioning` with no type or `VersioningType.URI` adds a version part, while `HEADER`, `MEDIA_TYPE` and `CUSTOM` add none. `defaultVersion`, a controller's `@Controller({version})` or `@Version` and a method's `@Version` give the versions (an array gives each address, `VERSION_NEUTRAL` gives none, and no default version with no annotation gives none). Its `prefix` is `v` by default, gives `ver-1` for `'ver-'` and `1` for `false`. Test files (`*.spec.ts`, `*.e2e-spec.ts`, `test/`) set nothing. A project with neither call keeps its routes as before.

A config rule (`on: config`) reads a field whose name is in `names` (or ends in `.` and that name) as a Python dict literal as written (`Q` row). Each entry is a dict with `task_key` holding the task name and `schedule_key` holding its schedule; comments between keys are skipped, a bare number (with an optional leading sign) is named `every <number> s`, and any other expression keeps its written text (`1+2` stays `1+2`). The task name is a constant string (a literal or a known constant, also one imported from a project file), resolved from the field's value; one it cannot work out adds one to `unresolved` and makes no schedule. The task is matched through `topic`, a template with `{task}`, to a function subscribed to that topic by an annotation rule. Its `Schedule` emit triggers that function. A call rule's `receiver` is also available to annotation rules as `$path`: Python supplies the dotted module path and name of the annotated function or class, taking the path from the project root its imports resolve from (`src/orders/tasks.py` is `orders.tasks`).

Java's client interfaces use the fact `http` with value `<verb> <path>`: `rules/java/jaxrs.json` and `rules/java/spring.json` carry the `@RegisterRestClient` and `@FeignClient` rules, and the value follower turns the fact on each method into a `REQUESTS` link from that method.

A rule with `on: class` and a fact emit writes the fact on the class node, in TypeScript too (`src/languages/typescript/link_class_facts.blood`). Angular's `support/typescript/angular/` gives each component its `selector` and `template`, each directive its `selector`, and each pipe `|<name>`.

Python also reads a method rule with `implements` and `method_name` whose emit is the fact `http` with value `<verb> collection` or `<verb> item`: it tells which standard actions a router class has, itself or from that base. `support/python/django/` holds those offers. The Python linker turns registered routers, `path` and `re_path` entries, `view.as_view()` (also with its verb-to-method map), `@action` methods, package re-exports and `urlpatterns` lists joined with `+` or extended with `+=` into endpoint nodes and `IMPLEMENTS` links to the handler. In a `re_path` pattern or an `@action` `url_path`, a parenthesised group becomes a parameter: `(?P<name>...)` becomes `{name}` and any other group `{}`, counting to its closing bracket through nested brackets, `[...]` and backslash escapes; a leading `^` and trailing `$` are dropped, and a backslash before a literal is removed. A pattern whose group does not close is kept as written. `path` uses its `<...>` names as before. A view, include or registration it cannot follow makes no endpoint and adds one to `unresolved`; the rest of the file still counts.

A class rule with `model_base` describes models and the tables they map to (`support/python/django/`, `support/python/data/sqlalchemy/rules.yaml`). `model_base` is the base type whose subclasses, also through project classes and library `extends`, are models; there may be several model rules, each with its own base and tables. `table_format` is the table name with `{app}` (the folder holding `models.py` or `models/`), `{model}` (the class name in lower case), `{snake}` (the class name in snake case) and `{table}` (no fallback: the class has a table only when `table_key` gives its name); the text before the first `{` is the prefix of a name that `table_key` sets. `meta_class`, `table_key` and `abstract_key` name the nested class whose fields set the table name and whether the class has no table; when `meta_class` is empty, `table_key` is a class field and a non-empty `abstract_key` is a class keyword (`K` row) that must be true for the class to have a table. `manager_name`, `manager_base` and `queryset_base` name the default manager attribute and the library types of a manager and a queryset; `related_key` names the keyword argument of a foreign key that gives the reverse attribute; `serializer_key`, `queryset_key` and `model_key` name the view fields that lead to a model and the serializer nested class field holding the model; `view_read_bases` and `view_write_bases` name the view base classes that read and write the table, and for a non-Django model rule `view_read_bases` also names the library types of read statement wrappers; `writes` names the methods and library types of write statements that write (other methods and wrappers read). A model class gets `MAPS_TO` its table, calls on its manager or queryset and calls on a known model instance get one `READS` or `WRITES` link for each function, table and kind, calls on a manager or queryset without a model type look at the model types of their arguments, a call that returns a library type carrying a model type gets a link too, and a view class gets `READS` (and `WRITES` from a write base) for the model its serializer or queryset names. A call that cannot give a model for a write method, or for a write statement passed to it (`session.exec(delete(X))`), is counted as unresolved. The library table's `$S` is the receiver's type, `$T` the type of the first argument, `$W` its awaited type and `$X` on `[x]` the type named by the subscript.

Python REST serializers (`support/python/django/rest-framework/`) are classes whose base ends in `Serializer`. A serializer's model is the `model_key` of its nested `meta_class`; calling `save` on it writes that model's table when it has one, and `MAY_CALL`s the serializer's own `create` and `update` methods when it defines them. A serializer with no model, such as one extending `serializers.Serializer`, gets only those `MAY_CALL` links. A view gets `READS` (and `WRITES` from a write base) for the models named by its `serializer_key`, its `queryset_key` and every return of its `get_serializer_class` method. A call of `get_object` on a view reads its models and has the view's model as its type; `get_queryset` and `filter_queryset` have the view's queryset type, and `get_serializer` has the view's serializer class as its type, so a serializer saved through a variable writes that serializer's model.

A class rule with `model_base` also describes Go models and the tables they map to (`support/go/data/gorm/rules.yaml`). `model_base` is the embedded library type whose structs are models; a struct with a field tag named by the var `tag` is a model too. A method whose name is the var `table_method` and returns a constant string overrides `table_format`; else `table_format` gives the table name with `{model}` (lower case), `{snake}` (snake case) and `{plural}` (snake case, pluralized as GORM does it). The vars, whose `default` values are comma-separated names, also give `reads` and `writes` (the table methods), `chains` (methods that return the database value and keep the model named by `model_method`) and `db_types` (the library type names of the database value). `writes` in the rule lists the writing methods. A model type gets `MAPS_TO` its table node, named by the table itself; a call of a read or write method on a database value gets `READS` or `WRITES` the table of its model argument (a variable, address, slice, field or parameter), else of the model named by `model_method` in the receiver chain. A type that cannot be worked out, such as `interface{}`, gives no link and adds one to `unresolved`; a call with another type gives nothing.

The linking step of each language counts the matches of each rule id and writes to `index.log` one line for every id that matched at least once: `rule <id> <count>`, sorted by id. Two entries of a table with the same id are counted together. For Python, TypeScript and Go, rules whose emission is handled directly by the linker (viewset, config, repository, topic and model rules) are counted there as well. `tools/examples.py --rules` adds these lines over all examples and prints each rule id of `rules/*/*.json` that matched nowhere as `never used: <id>  <file>`, then `<n> rules, <m> never used`; tables that are JSON objects (`library.json`) are not rules, and a failed example contributes no matches.

C# tables of EF Core stand in `rules/csharp/ef.json`, one JSON object read by `src/link/rules.blood` and applied by the C# linker. The build writes it from `support/csharp/data/entity-framework/model.yaml`: a map whose `output` line names the file and whose other keys give the JSON object. An unknown key stops the build with file and line. Its `id` counts each mapped entity; `owner_base` names the base type of contexts; `model_builder` names the model-builder type; `set_type` names the generic set type; `query_types` names the set and query types whose methods are table operations; `set_method` names the context method that gives a set of a type; `entity_method` names the model-builder method that gives a builder for a type; `table_method` and `table_attribute` name the method and attribute that give a table name; `config_interface` names the generic configuration interface that gives the entity of its implementing class; `writes` names the set and query methods that write (all other calls on a set or query read); `owner_writes` names the context methods that write the type of their first argument. A subclass of `owner_base` is a context. Each `DbSet<T>` property of a context maps `T` to a table named as the property; `[Table]` and then `ToTable` override the name, and `ToTable` on `IEntityTypeConfiguration<T>` or on `Entity<T>()` whose receiver is a model builder, a context or an unknown type (also inside its callback) maps `T` even without a `DbSet` property. A table is one shared `SCOPE.Datastore` node with the rule id, and the entity gets `MAPS_TO` it. A call on a set or query gets `READS` or `WRITES`; `Set<T>()` reads unless it is the receiver chain of a write, and only when its receiver is a context or an unknown generic type parameter; a context write gets `WRITES` when its first argument's type is mapped; a query `from` or `foreach` source gets `READS`. `SaveChanges` and `SaveChangesAsync` do nothing by themselves, and a `DbSet` property of a class that is no context does nothing. One link is made for each function, table and kind.

Python route rules carry the words for decorators, container constructors, view registration and class views in `rules/python/flask.json` and `rules/python/fastapi.json`. An annotation rule with an `http` emit fact makes each of its triggers a route decorator: its fixed values give the default `verb`, the optional `methods` annotation argument that lists verbs instead, and the `path` annotation argument (default `value`). A call rule with fact `route-container` makes its methods container constructors; the value starts with `group` or `root`, and a `prefix=<arg>` token names the constructor argument holding a group's prefix. A call rule with fact `route-call` gives a route operation: `register` (with `target=<arg>`, optional `prefix=<arg>` and optional `prefixes=join` or `prefixes=replace`), `add` (with `path=<arg>`, `view=<arg>` and optional `methods=<arg>`), or `view` (a class view factory). Each `<arg>` is `<position>:<keyword>`: the positional index or keyword name that holds it. Method rules with `implements`, `method_name` and an `http` emit fact give the HTTP verb of each method of a class view. A route decorator and a `register` or `add` call are tied only to a receiver that a container constructor made in the project, at module level or in a local variable, or to a parameter passed one from a call; `register` also needs its target to be a group container. Without `methods`, `add` with a class view gives every verb of the view. The linker builds the include graph of containers across files: a container no registration includes is its own root, a container reached by two registrations gets both addresses, and a cyclic registration stops at the container already on the way and adds one to `unresolved`, while the routes before it are still made. A `group`'s routes take the prefix of its registration when one is given, else the group's own prefix; `prefixes=join` joins the registration prefix to the group's own prefix, while `prefixes=replace` (the default) lets a registration prefix replace the group's own prefix. A prefix that cannot be worked out is left empty in the address and adds one to `unresolved`, while the route is still made. A decorator whose path is a `Depends(..)` call makes no endpoint.

Django Channels (`support/python/django/channels/`) uses the rule facts `channel-consumer`, `channel-lifecycle`, `channel-asgi` and `channel-send`. A class with one of the consumer bases is a consumer; its project methods give the event handlers by method name, and its `connect`, `receive`, `receive_json` and `disconnect` methods are its connection methods where they are written. A `path` or `re_path` in `websocket_urlpatterns`, a `URLRouter` list (also joining lists with `+`), or an `include` of another routing list makes an endpoint `http:WS:<address>` at the pattern's line, with a `ROUTES_TO` link to the consumer class of `Consumer.as_asgi()` and `IMPLEMENTS` links from its connection methods to the endpoint. The lists are followed across files, and an include's prefix is joined to the patterns it includes; an included module is not also a root, and an address made twice is one endpoint. A call of `group_send` on a channel layer, including through `self.channel_layer` and through `async_to_sync(layer.group_send)(...)`, reads the `type` key of its message dictionary; a constant string or a variable that holds one gives the method name with dots as underscores, and the calling function gets `MAY_CALL` to that method of every consumer that writes it. An unknown type value, or no consumer with the method, gives no link.
## Examples (`tools/examples.py`)
An example's `expected/` holds `graph.txt`, an optional `answers.txt` and an optional `counts.txt`. A line of `counts.txt` is `<counter> <number>` for a counter of `index.log`: `calls`, `project`, `library`, `unresolved`, `may_call`, `from`, `most`, `nodes`, `fields`, `links`, `between` or `facts` (counters of several lines are added). Only the counters that stand in `counts.txt` are compared; `--write` renews it only when the example already has it. `--edit` also edits the documents of the docs step: `.html`, `.sql`, `.jrxml`, `.ktr`, `.kjb`, `.tf` and `.tfvars`.

## Measures (`metrics.jsonl`)
Every index run and every question (command line or MCP) appends one JSON object to `<index folder>/metrics.jsonl` (for `~/.grafel`, under the index folder, never the repository). Nothing in it names code, a path, a user, a question text or a time of day. `GRAFEL_METRICS=0` turns the log off; a folder that cannot be written gets no line and no message.

An index line has, in this order: `v`, `kind` (`index`), `day` (`YYYY-MM-DD`), `program` (the first 12 characters of the program mark, or of the version), `os`, `cores`, `memory_mb`, `cores_used`, `reason` (`first`, `changed`, `nothing` or `new program`), `files`, `bytes`, `changed`, `languages` (files by language), `unsupported` (files by ending from `rules/endings.json`, or `other`), `nodes`, `links`, `unknown_calls`, `syntax_errors`, `left_out`, `seconds`, `peak_mb`, `peak_step`, `steps` (each step maps to `[seconds, peak_mb]`, from the same measures `--times` reports), `index_mb`, `exit`, and `error`. On success `exit` is 0 and `error` is empty; a failed step writes the stage and failure kind, such as `stage-facts: exit 1`, and never its message.

A question line has: `v`, `kind` (`question`), `day`, `program`, `question`, `ms`, `refresh_ms`, `answer_bytes` and `found`. The file keeps its last 500 lines; once it has more than 600, the oldest are removed. Appends are one write in append mode, so lines from programs writing at the same time stay whole.

## Report (`grafel-report.md`)
`grafel report [FILE]` reads `metrics.jsonl` of every index under `$GRAFEL_HOME/repos` and writes one Markdown file, by default `grafel-report.md` in the current folder. It refuses an existing `FILE` with exit 2; with no index or no measures log it exits 4. A line that is not valid JSON with a known `index` or `question` shape is skipped and counted. Nothing in the report names a repository, a path, a user or a question text.

The file has: (1) machine and program from the latest index line (`os`, cores, memory, program, day); (2) one table per index, named `repository 1`, `repository 2` in descending order of files, from its last successful index line: files, source size, index size, languages, nodes, links, unknown calls with its share of `links + unknown_calls`, files with syntax errors, files left out and unsupported endings; (3) times of successful index lines grouped by reason (`first`, `changed`, `nothing`, `new program`) with middle and slowest seconds, the largest peak memory and its step, and the five slowest step labels by their slowest run; (4) questions grouped by kind with count, middle and slowest milliseconds, and the share that found nothing; (5) failed index lines by count, step and failure kind; (6) the last 50 raw lines of all logs, in time order of the log files, inside a code block, with the total read and skipped counts; and (7) empty lines under `What did you ask?`, `What was wrong or missing?` and `What helped?`.
