# bloody-treesitter

Blood ships a package `tree_sitter`, which parses with tables that are already loaded. This package loads grammars from libraries at run time and has a time limit.

Tree-sitter grammars loaded at run time, without garbage in Blood. A grammar is a shared library in a
pack folder beside `grammar.json` and `query.scm`; no grammar is linked into the program, and each
`Parser` is a linear value that must be closed on every path.

## What it can do

- find the newest pack of a grammar under a root folder (`find_grammar_pack`) and open a pack
  (`Parser.open`), loading its grammar library with `dlopen`/`LoadLibrary` while running;
- parse one source file into a flat tree of nodes (`Parser.parse`, `Parser.parse_within`), with a time
  limit that cancels parsing or query matching (`TooSlow`);
- run the pack's tree-sitter query and return captures (`Tree.captures`), including the fast path for
  a query that only lists node kinds;
- look up kinds and fields by name once per parser (`kind_id`, `field_id`, `kind_if_any`,
  `kind_or_none`, `field_or_none`), and read node kind, field, byte and line ranges, parent, next
  sibling, children, named children, text and error state;
- keep a small pool of closed parsers for the same library and query, so repeated batches do not pay
  the query compile cost again;
- use one grammar from several worker threads (`TsFlat` is `shareable`; each worker owns its parser);
- scan bytes for any of a list of NUL-ended texts (`TsFlat.names`) and read process CPU time and peak
  resident memory (`TsFlat.usage`).

## What it cannot do

- download or install grammar packs; the caller supplies the folder;
- edit a tree incrementally or parse several languages in one parser;
- validate that a query uses the capture names your program expects beyond returning the captures and
  names the grammar gives;
- work without a C compiler and linker for its C wrapper and the tree-sitter runtime;
- provide grammars: every grammar pack is a separate shared library built for the target platform.

## Requirements

Blood `0.0.27`.

The package needs these C files, all inside the package:

- `src/c/ts_flat.c`: the wrapper bound by `extern service TsFlat` (and `src/c/win.h` for Windows paths);
- `vendor/core/include/tree_sitter/api.h` and the tree-sitter runtime C sources under `vendor/core/src/`
  (the single compilation unit is `vendor/core/src/lib.c`; it includes the other `.c` files).

`package.blood` names `src/c/ts_flat.c` and `vendor/core/src/lib.c`, the include folders
`vendor/core/include` and `vendor/core/src`, and declares the symbols `tsf_*`. A user depends on the
package with `allow_ffi: true` and provides `bloody.treesitter.TsFlat` in `main` or in tests.

`tools/build-fixtures.sh` builds the Java, JavaScript, Python and Go grammar fixture packs and broken packs
that the tests and example use under `tests/built/` (not committed).

## Example

Put this package in a folder named `bloody-treesitter`, and create `workspace.blood`:

```blood
Workspace {
    members: [".", "bloody-treesitter"]
    toolchain: "0.0.27"
}
```

Create `package.blood`:

```blood
Package {
    name: "example"
    entry: "app.main"
    deps: [Dep { name: "bloody_treesitter", source: .Path { path: "bloody-treesitter" }, allow_ffi: true }]
}
```

Create `main.blood`:

```blood
namespace app

pub fn main() -> u8 needs { std.sys.Fs, std.sys.Stdio } {
    provide { bloody.treesitter.TsFlat } {
        let src = b"class A { int f() { return g(1); } }"
        let out = try {
            let p = bloody.treesitter.Parser.open("packs/java/v0.23.5")?
            defer p.close()
            let t = p.parse(src)?
            if t.has_error { "syntax error\n" } else { "${std.text.from_utf8_slice(t.text(0, src)) ?? ""}\n" }
        } catch {
            bloody.treesitter.NotInstalled { .. } => "not installed\n",
            bloody.treesitter.CannotLoad { .. } => "cannot load\n",
            bloody.treesitter.NoSymbol { .. } => "no symbol\n",
            bloody.treesitter.BadGrammar { .. } => "bad grammar\n",
            bloody.treesitter.BadQuery { .. } => "bad query\n",
            bloody.treesitter.TooSlow { .. } => "too slow\n",
            bloody.treesitter.ParseFailed { .. } => "parse failed\n",
            std.sys.IoError { .. } => "io error\n",
        }
        let ok = try { std.sys.Stdio.write_out(std.bytes.of_str(out))?; true } catch { std.sys.IoError { .. } => false }
        if ok { 0 } else { 1 }
    }
}
```

Put a grammar pack in `packs/java/v0.23.5/` with `grammar.json` (language, source, version, abi, extractor),
`query.scm`, and `grammar.dylib` (or `grammar.so`, `grammar.dll`) exporting `tree_sitter_java`. Build and
run:

```sh
blood build app.main -o app
./app
```

It prints:

```text
class A { int f() { return g(1); } }
```

The same idea is in `example/`, which is its own workspace member and is built and run by `tools/check.sh`
after `tools/build-fixtures.sh` makes its pack under `tests/built/`.
