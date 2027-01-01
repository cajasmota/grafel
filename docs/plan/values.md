# Values and wrappers: who needs what, who offers it (milestone 2)

One mechanism for all technologies. It answers "which function asks for `GET /buildings`", "who sends to this queue", "who offers this address", also when the library is called through functions of the project, whatever they are called.

## The idea
A table names the library calls (`axios(x)`, `sqs.send(...)`, `app.get(path, handler)`) and where the address stands in their arguments. The address is an expression. It is followed to a value; what stays open is a **parameter of the function around the call**. Then this function is a call of the same kind itself (a **made row**), and the same step is done with its callers. When nothing is open any more, the fact belongs to that function.

The complete behaviour is in `tools/reference/values/` (Python, tested on real frontends: 599 of 602 known calls found, 4 too many, no wrapper named). **The port has to print what `run.py` prints.** Why it is built this way: the notes at the end.

## Modules: `src/systems/values/`, namespace `grafel.values`
| File | Holds | Reference |
|---|---|---|
| `value/value.blood` | values as numbers in one arena, and what is done with them | `engine.py` up to `is_test` |
| `build/tree.blood` | a file's tree from its `Z` row | `trees.py` |
| `build/model.blood` | functions, classes, names of one file | `model.py` |
| `build/files.blood` | files, imports, exports, which file an import means, callers from graph.db | `index.py` |
| `eval/eval.blood` | the value of an expression | `Engine.ev` to `Engine.default` |
| `eval/call.blood` | the value of a call, arguments, parameters bound to them | `Engine.args`, `evcall`, `callee`, `binder` |
| `eval/library.blood` | library calls, from `rules/needs/*.json` | `tables.py`, `Engine.library` and what it calls |
| `eval/wrappers.blood` | made rows, callers, the work list | `Engine.emit` to the end |
| `needs/offers.blood` | offers made by calls, from `rules/needs/offers.json` | |
| `run/run.blood` | the stage: which files start it, what it writes | `run.py` |

`src/systems/calls` (the same for AWS alone, without wrappers) is replaced by it at the end of the milestone and removed.

## Values
A value is a number. Equal values have the same number, so comparing is comparing two numbers, and nothing is copied. Kinds: text; joined parts; one of several; a parameter's place (function, position, path of fields); a field of the object; a default (`a ?? b`); a choice with its condition (`c ? a : b`); an object with its keys and spreads; an instance of a class or a library object; a function; a module; a setting (its key); unknown, with the reason. Limits: 8 alternatives, 40 parts, 30 steps deep.

## In the graph
- An **offer** is what exists today: an endpoint node (kind 7, `http:GET:/users/{id}`) with IMPLEMENTS from its handler.
- A **need** is a link REQUESTS from the function to the endpoint. Addresses are compared in one form: each variable part is `{}`, no query, no slash at the end, verb equal or ANY. A fixed route wins over one with a variable at that place.
- Several offers of one address (two services): a link to each, marked `one of N`. No offer: an endpoint node without a handler, so that the question "what does this need that nobody offers" has an answer.
- An address that is only a variable gives nothing in the graph. It is counted, with the reason.

## Learned with the prototype
1. A function is a wrapper only when its own text says nothing about the address, or every caller gives text. `getOrder(id)` with `/orders/${id}` is the user of the address.
2. A choice stays together: `isNew ? post("/a") : put("/a/1")` is two facts, not four.
3. An unknown key into a known object (`VERBS[x]`) is one of its values.
4. Callers come from the graph and from the imports.
5. A method with the name of a library's operation needs the type of its receiver.
6. Test code is no caller.
7. A start of the address from the environment is a setting, kept beside the address and not part of it.

## What one run reads
A model of a file is built when a question first needs it, from its `Z` row and `graph.db`; it is not built for every file up front. `model.blood` keeps the loaded models in `Loaded`, passed as `mut` to the evaluation; when the kept models pass their byte limit the oldest one is dropped, and reading that file again gives the same function, class and tree numbers, so values that hold those numbers stay valid. The tree bytes are read from `syntax.facts` and the graph functions from `graph.db` when a model is built, and let go when the model is dropped. `Index` keeps imports, exports and call names as numbers (strings are interned once), reads each file's frame only when it is scanned, and builds once the maps from the `file` rows: Go files by folder, Java files by the last part of the path, files by node id, and `rev` (who imports a file). A Go struct field is worked out when it is asked for, looking only in files of its folder whose call names contain the type (`callnames`). Call sites come from the links of `graph.db` (`callers`) and the files that import it (`rev`), as `sites_` in the reference does, not from a walk over all calls. Maps and rules are borrowed, not cloned, on each call. The evaluator keeps expression values, callees, arguments and name lookups in `Eval` (bounded, cleared when full); a result that hit a depth or a circle is not kept. `Engine` keeps where a function sits and the file of a call node. A value or field written after a call is not used for it, unless both stand in one loop. A loop is the grammar's loop syntax (`B` rows of `syntax.facts`), not a shape of the tree, so Go `switch`, `if`, `select` and Python `with`, `if`, `try` are not loops. A file that imports a client from another file checks that file's imports for an HTTP library too, including TypeScript imports that are not relative. The AWS side reads only the graph nodes and files of the facts it works on; it keeps no map of the whole graph and reaches the graph one unit at a time.

### Time (`needs` step, best of runs)
- 1,535 copies of the values examples (20,031 files): `needs` 2.48 s -> 2.00 s (peak 122 -> 117 MB).
- Changes measured on the last input: keeping values, callees, arguments and lookups by (file, function, node), viewing trees instead of copying them, skipping HTTP and non-AWS checks on AWS-only files, deduplicating units by start, and bounding the caches; graph functions and tree bytes are read only for a file while its model is kept.
