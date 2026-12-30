# bloody-sqlite

SQLite without garbage in Blood: a small linear wrapper over the SQLite 3 C library for programs that manage
their own resources. A connection (`Db`) and a prepared statement (`Stmt`) must be closed on every path.

Blood ships a SQLite package of its own, `bsqlite`. This one compiles the original C sources of SQLite and makes
the compiler check that everything opened is closed. The two have not been compared yet.

## What it can do

- open a database for new output (`open_new`, written beside the final file as `path.part` and renamed by
  `finish` after `PRAGMA quick_check`), for editing (`open_edit`, write-ahead log), or for reading
  (`open_read`); continue an unfinished new file with `reopen_new`; copy a file as an edit part with
  `open_part_copy`;
- run statements (`exec`), transactions (`begin`, `commit`), prepared statements with null, integer, text
  and blob parameters (`prepare`, `bind_*`, `step`, `reset`, `finalize`), and read columns as signed
  64-bit integers, UTF-8 text or bytes;
- insert a whole table of `u32` or `i64` columns in one call (`insert_columns_u32`, `insert_columns_i64`)
  or one text column from byte offsets (`insert_text_column`);
- copy a database file, using a file-system clone when possible (`copy_file`), check a connection with
  `PRAGMA quick_check` (`check_text`), and pass the raw connection handle to other C code (`handle_of`).

## What it cannot do

- use one connection from more than one thread: SQLite is compiled with `SQLITE_THREADSAFE=0`;
- load SQLite extensions (`SQLITE_OMIT_LOAD_EXTENSION`), stream large blobs, use SQLite's backup API, or
  register custom SQL functions;
- change SQLite's compile options from Blood; they are fixed in `src/c/db_sqlite.c`;
- avoid the C compiler and linker for its implementation.

## Requirements

Blood `0.0.28`.

The package needs these C files, all inside the package:

- `src/c/db_flat.c`: the wrapper bound by `extern service DbFlat`;
- `src/c/db_sqlite.c`: the single place that includes the SQLite amalgamation with its options;
- `vendor/sqlite/sqlite3.c` and `vendor/sqlite/sqlite3.h`: SQLite 3.45.1 (see `vendor/sqlite/README.md`).

`tools/build-libs.sh` compiles `src/c/db_sqlite.c` once into `vendor/built/libbloodysqlite.a` (and
`vendor/built-x86_64/` on Intel macOS). `package.blood` names `src/c/db_flat.c`, the include folder
`vendor/sqlite`, and the library `bloodysqlite` in `vendor/built`, and declares the symbols `bsq_*`. A user
depends on it with `allow_ffi: true` and provides its C service in `main`.

## Example

Put this package in a folder named `bloody-sqlite` and create `workspace.blood`:

```blood
Workspace {
    members: [".", "bloody-sqlite"]
    toolchain: "0.0.28"
}
```

Create `package.blood`:

```blood
Package {
    name: "example"
    entry: "app.main"
    deps: [Dep { name: "bloody_sqlite", source: .Path { path: "bloody-sqlite" }, allow_ffi: true }]
}
```

Create `main.blood`:

```blood
namespace app

pub fn main() -> u8 needs { std.sys.Clock, std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    provide { bloody.sqlite.DbFlat } {
        let out = try {
            let t = std.r#test.TempDir.with_prefix("bsq")?
            defer std.r#test.TempDir.close(move t)?
            let path = std.r#test.TempDir.join(t, "example.db")?
            let db = bloody.sqlite.Db.open_new(path)?
            let made = try {
                db.exec("CREATE TABLE item(name TEXT, n INTEGER)")?
                db.begin()?
                db.exec("INSERT INTO item VALUES ('a', 1), ('b', 2), ('c', 3)")?
                db.commit()?
                let q = db.prepare("SELECT count(*) FROM item")?
                defer q.finalize()?
                let _ = q.step()?
                "count=${q.column_i64(0)}\n"
            } catch {
                bloody.sqlite.DbError { code, text } => "sqlite $code: $text\n",
            }
            let done = try { db.finish()?; true } catch {
                bloody.sqlite.DbError { .. } => false,
                std.sys.IoError { .. } => false,
            }
            if done { made } else { "finish failed\n" }
        } catch {
            std.sys.IoError { .. } => "io error\n",
            bloody.sqlite.DbError { code, text } => "sqlite $code: $text\n",
        }
        let ok = try { std.sys.Stdio.write_out(std.bytes.of_str(out))?; true } catch { std.sys.IoError { .. } => false }
        if ok { 0 } else { 1 }
    }
}
```

Build and run it from the workspace folder:

```sh
bloody-sqlite/tools/build-libs.sh
blood build app.main -o app
./app
```

It prints:

```text
count=3
```

The same idea is in `example/`, which is its own workspace member and is built and run by `tools/check.sh`.
