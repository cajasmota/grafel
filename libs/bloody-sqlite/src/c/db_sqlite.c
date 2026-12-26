// The one place where SQLite is compiled into the library. Its options are set here, before sqlite3.c is read, so no
// other C file sees them. The version, origin and checksums are in vendor/sqlite/README.md. Do not edit sqlite3.c.
#define SQLITE_THREADSAFE 0
#define SQLITE_OMIT_LOAD_EXTENSION 1
#define SQLITE_ENABLE_FTS5 1
#define SQLITE_DEFAULT_MEMSTATUS 0
#define SQLITE_DQS 0
#define SQLITE_TEMP_STORE 1
#define SQLITE_OMIT_SHARED_CACHE 1
#include "../../vendor/sqlite/sqlite3.c"
