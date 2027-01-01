# Writing Blood here

Version 0.0.30. Every snippet in the last section is a real test that passes; copy from it. For anything else: `$BLOOD guide std`, `$BLOOD guide language`, `$BLOOD guide traps`, `$BLOOD show <name>`. Do not guess a library function. The error usually names the right one.

## Rules that trip people up
| Do | Not |
|---|---|
| `let x = 0` and then `x += 1` | `let mut x` |
| `f(mut x)` when the parameter is `mut`; `v.push(x)` needs nothing | |
| `.Some(x)`, `.None`, `.Ok(x)`, `.Err(e)` | `Some(x)` on its own |
| `x.to_u32()` (**does not trap:** 5,000,000,000 becomes 705,032,704; check the size first where it can be too large) | `x as u32` |
| `s.len()` | `s.len` |
| `"text $name ${a.b}"`, and `$$` for a dollar | `"a" + "b"` |
| `// comment` | `/* comment */` |
| `slice.to_vec()` to own a slice, `.clone()` to copy a value | `.to_owned()` on a slice |
| `for i in 0..xs.len()` | `.enumerate()` |
| `m.modify(k, { v => ... })`, `m.push_entry(k, item)` | `m.get_mut(k)` |
| `match m.get_view(k) { .Some(v) => ..., .None => ... }` | `m.get_view(k) ?? []` |
| pass a closure directly as an argument | store it in a variable or field |
| `xs.any({ x => x > 0 })` inside an `if` header | a trailing `{ }` closure there |

- **Failures** are part of the signature: `fails { grafel.wire.Corrupt }`. `?` passes them on. A `catch` must name each one.
- **Outside access** is part of the signature: `needs { std.sys.Fs }`. Pure functions have neither. Keep them that way.
- **Things you must close** (files, `Parser`, `Graph`, mapped files) are checked by the compiler on every path, including `?`. Write `defer x.close()` on the next line after opening. For files: `defer std.sys.Fs.close_quiet(move fd)`.
- **Arithmetic traps** on overflow and on `a - b` below zero. For hashes use `@overflow(wrap)`.
- **Parameters are borrowed.** To keep one, take it with `move` or `.clone()` it. Returning part of a parameter needs a copy, or positions (`grafel.wire.Span`).
- **An empty `[]`** needs a type: `let v: Vec<u32> = []`.
- **Order.** `Map` keeps insertion order. Go maps do not, so where Go sorts keys, sort them here as well.
- **Strings are UTF-8.** Source files may not be. Keep file content as `Vec<u8>`. Cut with byte positions on bytes, never on `str`.

- **Arrays pass as slices.** A `[u8; 16]`, `Vec<u8>` or `Bytes` can be given where `[u8]` is expected.
- **A plain `fn` counts as public.** Write `priv fn` for helpers. `lint` reports `unwired_export` for anything public that `main` does not reach yet; for agreed `pub` signatures, ignore it.
- **Parallel work.** Workers may only use services declared `shareable`. For C functions the order of words is `shareable extern service`.
- **`str` to bytes:** `std.bytes.of_str(s)`. **A catch-all that passes failures on:** `_ => ?`.
- **Two closable values in one function:** if opening the second can fail, open it in a helper that does its own `defer`.
- **`match try f() { ... }` does not parse.** Write `try { f()? } catch { Bad { .. } => ... }`.
- **Names from other namespaces** are always written in full: `grafel.wire.op(...)`.
- **Characters** are `'/'`, never `b'/'`. **An optional value from a map** is `m.get_cloned(k)`; `get_view` lends it.
- **Cloning inside a loop** can be refused (`clone_in_loop`); move the work of one round into a small function.
- **`if let`** is `if x is .Some(v) { ... }`. **Returning an element of a borrowed list** needs `.clone()`.
- **Do not flush a sink per file.** Opening files thousands of times cost 40 seconds; flush every 20,000 records.

## Packages under libs/
- A library lives in `libs/bloody-NAME/` with its own `workspace.blood`, `package.blood`, `LICENSE`, `.gitignore`, `tools/check.sh`, `README.md`, tests and `example/`; `blood new --lib libs/bloody-NAME` starts it.
- The root `workspace.blood` lists `"."`, `libs/bloody-NAME` and `libs/bloody-NAME/example`; put `toolchain` only in `workspace.blood`, never in a member package.
- The library namespace has no `grafel` (for example `bloody.mcp`, `bloody.treesitter`); the root package names it by folder with `Dep { name: "bloody_mcp", source: .Path { path: "libs/bloody-NAME" } }`.
- The example is its own workspace member depending on the library by `..`, and the library's `tools/check.sh` builds and runs it under a second; the root `tools/check.sh` calls it.
- `README.md` says what it is, what it can and cannot do, one complete example, the Blood version, and the C files it needs (none if it has no `ffi`).

## Verified snippets
```blood
namespace snip

struct P { n: u64, s: str }

fn step(x: u64) -> u64 needs { std.tasks.Tasks } {
    let xs: Vec<u64> = [1, 2, 3, x]
    let ys = std.tasks.par_map_dynamic(xs, 1, { v => v * 2 })
    let t = 0
    for y in ys { t += y }
    t
}

test "vec and sort" {
    let v: Vec<P> = [P { n: 3, s: "c" }, P { n: 1, s: "a" }]
    v.sort_by { a, b => a.n.cmp(b.n) }
    assert v[0].s == "a" && v.len() == 2
    let ks: Vec<u32> = [3, 1, 2]
    std.slice.sort_u32(mut ks)
    assert ks == [1, 2, 3]
}
test "maps" {
    let m: Map<str, Vec<u32>> = []
    m.insert("a", [1])
    let found = m.modify("a", { l => l.push(2) })
    assert found
    m.push_entry("c", 9)
    let _ = m.remove("c")
    let n = match m.get_view("a") { .Some(l) => l.len(), .None => 0 }
    assert n == 2
    assert !m.contains("b") && m.get_cloned("b") is .None
    for k in m.keys_view() { assert k == "a" }
}
test "bytes and text" {
    let b: Vec<u8> = b"abc"
    let s = std.text.from_utf8(b.clone())?
    assert s == "abc" && b.view_of()[1..].to_vec() == b"bc"
    let j = std.text.join(["a", "b"], ";")
    assert j == "a;b" && "x.y.z".split(".").len() == 3 && j.replace(";", ",") == "a,b"
    assert (try "x.y".find(".")).ok() is .Some(1)
    assert b.view_of().starts_with(b"ab")
}
fn write_two(path: str) needs { std.sys.Fs } fails { std.sys.IoError } {
    let fd = std.sys.Fs.open(path, .Append)?
    defer std.sys.Fs.close_quiet(move fd)
    std.sys.Fs.write_all(fd, b"hello")?
    std.sys.Fs.write_all(fd, b" you")?
}
fn read_part(path: str, at: u64, len: u64, mut into: std.bytes.Bytes) -> u64 needs { std.sys.Fs } fails { std.sys.IoError } {
    let fd = std.sys.Fs.open(path, .Read)?
    defer std.sys.Fs.close_quiet(move fd)
    std.sys.Fs.read_at(fd, at, len, mut into)?
}
test "files" {
    provide { std.sys.MemFs } {
        std.sys.Fs.make_dir_all("/d")?
        write_two("/d/f")?
        let into = std.bytes.Bytes.new()
        let n = read_part("/d/f", 6, 3, mut into)?
        assert n == 3 && into.to_str()? == "you"
    }
}
test "tasks" { provide { std.tasks.PoolTasks } { assert step(4) == 20 } }
test "process" {
    provide { std.sys.Host } {
        let o = std.sys.Process.run_status(std.sys.Command { args: ["hi"], ..std.sys.command("echo") })?
        assert o.stdout == "hi\n"
    }
}
test "loops over a slice, and options" {
    let xs: Vec<u64> = [5, 6]
    for i in 0..xs.len() { assert xs[i] == 5 + i }
    let o: Option<u64> = .Some(3)
    let .Some(v) = o else { assert false; return }
    assert v == 3 && (o ?? 0) == 3
    let w = match v { 3 => "three", _ => "other" }
    assert w == "three"
}
```

## Found while writing graph.db
What the compiler refused, and what fixed it. Each line is a message that was seen.
- `unbound_name: Db is not bound; did you mean bloody.sqlite.Db?` → names from another namespace are written in full, in the types and in `needs { }` and `fails { }` too: `bloody.sqlite.Db`, `bloody.sqlite.Stmt`, `bloody.sqlite.DbFlat`, `bloody.sqlite.DbError`.
- `type_mismatch: expected std.Vec<u8>, found [u8]` (`std.text.from_utf8`) → `std.text.from_utf8_slice` takes a slice; it fails with `std.Malformed`, so it is in a `try` with `std.Malformed { .. } => ...` and `_ => ?`.
- `unhandled_failure: facts_match raises bloody.sqlite.DbError` → a call that returns `bool` and fails still needs `?`.
- `non_exhaustive_match: this catch does not cover every case` → `_ => ?` passes on the rest.
- `convention_mismatch: takes argument by mut, but this argument is view` → `put_link(..., mut facts)` at the call site.
- `service_wiring: this call needs std.sys.Env` → `needs { std.sys.Env }` on the function, and on each function above it.
- `duplicate entry bloody.sqlite.DbError in effect row` → after a script added an effect to many `fails` lists, a second pass added it twice; check the lists after a bulk edit.
- `unreachable_catch_arm: std.sys.IoError is not known to reach this catch` → name only the failures the `try` body can raise.
- `linear_not_consumed: db must be consumed before scope exit` (in a test) → an early `?` between `open_new` and `close` leaks the file. Compute the asserts in a helper that returns `"ok"` or the first difference, then close.
- Not a compiler message, but a trap: `Db.close` removes the unfinished `.part` file, so a process that must leave the file for the next one calls `Db.close_keep` (added to `libs/bloody-sqlite/db.blood`), not `close`.
- Worked as written: a multi-line string literal in `db.exec` for the schema; `defer s.finalize()?`; `if x is .Some(v)`; `m.get_cloned(k)` with a key that is built inside the function.
- **A small function that returns `view` of a large struct can cost a lot.** Measured with 0.0.23: `fn held(ld: Loaded, f: u64) -> view FileModel` with two returns, called 34 million times, took 15 of 17 seconds, with memory copies at the top of the profile. Written out where it is used, `ld.ms[ld.slot[f].to_u64()]`, the same run takes 2.7 seconds.
