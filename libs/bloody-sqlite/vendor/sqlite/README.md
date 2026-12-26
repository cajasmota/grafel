# SQLite in vendor/sqlite

- **Version:** SQLite 3.45.1 (`#define SQLITE_VERSION "3.45.1"` in sqlite3.h)
- **Origin:** the amalgamation that comes with mattn/go-sqlite3 v1.14.22, with one include line changed. The changed line was not identified in this folder (no upstream copy here to compare with); the file is used as it is. Do not edit `sqlite3.c`.
- **License:** public domain (SQLite's own dedication, in both files: "The author disclaims copyright").
- **SHA-256:**
  - `sqlite3.c` `12e49f5061906b3bc85c80f3f6bc2fd6119b362a65e039323f4257d100ac7ffe`
  - `sqlite3.h` `9c211d8da9974c184a57ac310e8c512a78645bf4257f404eda2fb2824113a960`

## How it is compiled
Not compiled on its own. `src/c/db_sqlite.c` sets these options and then includes `sqlite3.c`, so they reach no other C file:

| Option | Why |
|---|---|
| `SQLITE_THREADSAFE=0` | each process has one connection, used by one thread |
| `SQLITE_OMIT_LOAD_EXTENSION` | no extensions loaded at run time |
| `SQLITE_ENABLE_FTS5` | word search (T40d) |
| `SQLITE_DEFAULT_MEMSTATUS=0` | no memory statistics kept per allocation |
| `SQLITE_DQS=0` | double-quoted strings are identifiers only, never text |
| `SQLITE_TEMP_STORE=1` | temporary tables and sort files on disk unless a pragma says otherwise |
| `SQLITE_OMIT_SHARED_CACHE` | not used |

`tools/build-libs.sh` compiles `src/c/db_sqlite.c` once into `vendor/built/libbloodysqlite.a` (or
`vendor/built-x86_64/` on Intel macOS). `package.blood` lists `src/c/db_flat.c` in `c_sources` and links that
library.
