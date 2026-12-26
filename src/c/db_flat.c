// The thin C layer over SQLite for grafel.db. Every name starts with db_. Blood sees handles as u64 (0 = none),
// texts and bytes as (pointer, length), results as an int code, and the text of a failure from db_last_text.
// One thread only: SQLite is built with SQLITE_THREADSAFE=0 and the last error is kept in one place.
// Codes: 0 is success; SQLite's own codes otherwise (100 = a row, 101 = done); ours start at 1001.
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <limits.h>
#ifdef _WIN32
#define GRAFEL_WIN_STATIC
#include "win.h"
#endif
#include "../../vendor/sqlite/sqlite3.h"

#define DB_BAD_ARG 1001     // a null or too long argument, or a mode that does not exist
#define DB_BAD_SHAPE 1002   // values that do not fit the statement: wrong count, or offsets out of order
#define DB_NO_STATEMENT 1003 // the text holds no statement (only spaces or a comment)

static int last_code = 0;
static char last_text[512] = "";

static uint32_t fail_code(int code, const char *text) {
  last_code = code;
  snprintf(last_text, sizeof last_text, "%s", text);
  return (uint32_t)code;
}

// SQLite's text for the connection, or for the code when there is no connection.
static uint32_t fail_db(sqlite3 *db, int rc) {
  const char *m = db ? sqlite3_errmsg(db) : NULL;
  if (!m) m = sqlite3_errstr(rc);
  last_code = rc;
  snprintf(last_text, sizeof last_text, "%s", m ? m : "unknown error");
  return (uint32_t)rc;
}

// Copies at most cap bytes and returns the length of all of them, so a caller can ask again with a larger buffer.
static uint32_t put(const void *p, size_t n, uint8_t *out, size_t cap) {
  if (out && p) memcpy(out, p, n < cap ? n : cap);
  return (uint32_t)n;
}

static char *cstring(const uint8_t *p, size_t n) {
  char *s = malloc(n + 1);
  if (!s) return NULL;
  if (n) memcpy(s, p, n);
  s[n] = 0;
  return s;
}

// SQLite's Win32 VFS uses the Win32 path limit unless the path itself carries the verbatim prefix.
// The C helper adds it for long paths and turns `/` into `\`.
static char *open_db_path(const char *p) {
#ifdef _WIN32
  wchar_t w[GRAFEL_PATH_MAX];
  char u8[GRAFEL_PATH_MAX * 4];
  char why[64];
  if (grafel_win_wide(p, w, GRAFEL_PATH_MAX, 1, why, sizeof why) &&
      grafel_from_wide(w, u8, sizeof u8)) {
    size_t n = strlen(u8);
    char *out = malloc(n + 1);
    if (!out) return NULL;
    memcpy(out, u8, n + 1);
    return out;
  }
#endif
  return cstring((const uint8_t *)p, strlen(p));
}

uint32_t db_version(uint8_t *out, size_t cap) {
  const char *v = sqlite3_libversion();
  return put(v, strlen(v), out, cap);
}

uint32_t db_last_code(void) { return (uint32_t)last_code; }

uint32_t db_last_text(uint8_t *out, size_t cap) { return put(last_text, strlen(last_text), out, cap); }

// mode 0: read and write, created if missing, write-ahead log.
// mode 1: read only; the file must exist.
// mode 2: read and write, created if missing, no journal and no syncing: only for a file that is renamed when complete.
// Every mode reads the header at once, so a file that is not a database is refused here, not at the first query.
uint64_t db_open(const uint8_t *path, size_t pn, uint32_t mode) {
  if (!path || pn == 0 || pn > 4000 || mode > 2) { fail_code(DB_BAD_ARG, "bad path or mode"); return 0; }
  char *raw = cstring(path, pn);
  if (!raw) { fail_code(SQLITE_NOMEM, "out of memory"); return 0; }
  char *p = open_db_path(raw);
  free(raw);
  if (!p) { fail_code(SQLITE_NOMEM, "out of memory"); return 0; }
  int flags = mode == 1 ? SQLITE_OPEN_READONLY : (SQLITE_OPEN_READWRITE | SQLITE_OPEN_CREATE);
  sqlite3 *db = NULL;
  int rc = sqlite3_open_v2(p, &db, flags, NULL);
  free(p);
  if (rc != SQLITE_OK) { fail_db(db, rc); sqlite3_close(db); return 0; }
  sqlite3_busy_timeout(db, 5000);
  const char *setup =
      mode == 0 ? "PRAGMA journal_mode=WAL; PRAGMA synchronous=NORMAL; PRAGMA cache_size=-8192; SELECT count(*) FROM sqlite_master;"
      : mode == 1 ? "PRAGMA query_only=1; PRAGMA cache_size=-8192; SELECT count(*) FROM sqlite_master;"
      : "PRAGMA journal_mode=OFF; PRAGMA synchronous=OFF; PRAGMA cache_size=-8192; SELECT count(*) FROM sqlite_master;";
  rc = sqlite3_exec(db, setup, NULL, NULL, NULL);
  if (rc != SQLITE_OK) { fail_db(db, rc); sqlite3_close_v2(db); return 0; }
  return (uint64_t)(uintptr_t)db;
}

uint32_t db_close(uint64_t h) {
  int rc = sqlite3_close_v2((sqlite3 *)(uintptr_t)h);
  return rc == SQLITE_OK ? 0 : fail_db(NULL, rc);
}

// Runs every statement of the text. No rows are returned.
uint32_t db_exec(uint64_t h, const uint8_t *sql, size_t n) {
  sqlite3 *db = (sqlite3 *)(uintptr_t)h;
  char *s = cstring(sql, n);
  if (!s) return fail_code(SQLITE_NOMEM, "out of memory");
  int rc = sqlite3_exec(db, s, NULL, NULL, NULL);
  free(s);
  return rc == SQLITE_OK ? 0 : fail_db(db, rc);
}

uint64_t db_prepare(uint64_t h, const uint8_t *sql, size_t n) {
  sqlite3 *db = (sqlite3 *)(uintptr_t)h;
  if (n > INT_MAX) { fail_code(DB_BAD_ARG, "statement too long"); return 0; }
  sqlite3_stmt *st = NULL;
  int rc = sqlite3_prepare_v3(db, (const char *)sql, (int)n, SQLITE_PREPARE_PERSISTENT, &st, NULL);
  if (rc != SQLITE_OK) { fail_db(db, rc); return 0; }
  if (!st) { fail_code(DB_NO_STATEMENT, "the text holds no statement"); return 0; }
  return (uint64_t)(uintptr_t)st;
}

// Releases the statement. Its last error, if any, is returned.
uint32_t db_finalize(uint64_t s) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  sqlite3 *db = sqlite3_db_handle(st);
  int rc = sqlite3_finalize(st);
  return rc == SQLITE_OK ? 0 : fail_db(db, rc);
}

uint32_t db_reset(uint64_t s) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  int rc = sqlite3_reset(st);
  return rc == SQLITE_OK ? 0 : fail_db(sqlite3_db_handle(st), rc);
}

// 100 when there is a row, 101 when the statement is done, otherwise an error code.
uint32_t db_step(uint64_t s) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  int rc = sqlite3_step(st);
  if (rc == SQLITE_ROW || rc == SQLITE_DONE) return (uint32_t)rc;
  return fail_db(sqlite3_db_handle(st), rc);
}

// Parameters are numbered from 1, as in SQLite.
uint32_t db_bind_null(uint64_t s, uint32_t i) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  int rc = sqlite3_bind_null(st, (int)i);
  return rc == SQLITE_OK ? 0 : fail_db(sqlite3_db_handle(st), rc);
}

uint32_t db_bind_i64(uint64_t s, uint32_t i, int64_t v) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  int rc = sqlite3_bind_int64(st, (int)i, (sqlite3_int64)v);
  return rc == SQLITE_OK ? 0 : fail_db(sqlite3_db_handle(st), rc);
}

// SQLITE_TRANSIENT: SQLite takes its own copy, so the caller's buffer may go at once.
uint32_t db_bind_text(uint64_t s, uint32_t i, const uint8_t *p, size_t n) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  if (n > INT_MAX) return fail_code(DB_BAD_ARG, "text too long");
  int rc = sqlite3_bind_text(st, (int)i, p ? (const char *)p : "", (int)n, SQLITE_TRANSIENT);
  return rc == SQLITE_OK ? 0 : fail_db(sqlite3_db_handle(st), rc);
}

uint32_t db_bind_bytes(uint64_t s, uint32_t i, const uint8_t *p, size_t n) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  if (n > INT_MAX) return fail_code(DB_BAD_ARG, "bytes too long");
  int rc = sqlite3_bind_blob(st, (int)i, p ? (const void *)p : "", (int)n, SQLITE_TRANSIENT);
  return rc == SQLITE_OK ? 0 : fail_db(sqlite3_db_handle(st), rc);
}

// Columns are numbered from 0.
uint32_t db_column_count(uint64_t s) { return (uint32_t)sqlite3_column_count((sqlite3_stmt *)(uintptr_t)s); }

// 1 integer, 2 real, 3 text, 4 blob, 5 null.
uint32_t db_column_type(uint64_t s, uint32_t c) { return (uint32_t)sqlite3_column_type((sqlite3_stmt *)(uintptr_t)s, (int)c); }

int64_t db_column_i64(uint64_t s, uint32_t c) { return (int64_t)sqlite3_column_int64((sqlite3_stmt *)(uintptr_t)s, (int)c); }

// The bytes of a text or blob column. The blob pointer is read before the length, as SQLite asks.
uint32_t db_column_bytes(uint64_t s, uint32_t c, uint8_t *out, size_t cap) {
  sqlite3_stmt *st = (sqlite3_stmt *)(uintptr_t)s;
  const void *p = sqlite3_column_blob(st, (int)c);
  int n = sqlite3_column_bytes(st, (int)c);
  if (!p || n < 0) return 0;
  return put(p, (size_t)n, out, cap);
}

// Prepares an insert with `want` parameters. On failure the error is set and NULL returned.
static sqlite3_stmt *prepare_insert(sqlite3 *db, const uint8_t *sql, size_t sn, uint32_t want) {
  if (sn > INT_MAX) { fail_code(DB_BAD_ARG, "statement too long"); return NULL; }
  sqlite3_stmt *st = NULL;
  int rc = sqlite3_prepare_v3(db, (const char *)sql, (int)sn, SQLITE_PREPARE_PERSISTENT, &st, NULL);
  if (rc != SQLITE_OK) { fail_db(db, rc); return NULL; }
  if (!st) { fail_code(DB_NO_STATEMENT, "the text holds no statement"); return NULL; }
  if (sqlite3_bind_parameter_count(st) != (int)want) {
    sqlite3_finalize(st);
    fail_code(DB_BAD_SHAPE, "the statement needs one parameter for each column");
    return NULL;
  }
  return st;
}

// Inserts a whole table of integers in one call. `v` holds the columns one after another, each with `rows` values:
// value of column c in row r is v[c * rows + r], where rows = vn / ncols. Runs inside the caller's transaction.
uint32_t db_insert_u32(uint64_t h, const uint8_t *sql, size_t sn, uint32_t ncols, const uint32_t *v, size_t vn) {
  sqlite3 *db = (sqlite3 *)(uintptr_t)h;
  if (ncols == 0 || vn % ncols) return fail_code(DB_BAD_SHAPE, "the values are not a whole number of rows");
  sqlite3_stmt *st = prepare_insert(db, sql, sn, ncols);
  if (!st) return (uint32_t)last_code;
  size_t rows = vn / ncols;
  uint32_t rc = 0;
  for (size_t r = 0; r < rows && !rc; r++) {
    for (uint32_t c = 0; c < ncols; c++) sqlite3_bind_int64(st, (int)c + 1, (sqlite3_int64)v[c * rows + r]);
    int s = sqlite3_step(st);
    if (s != SQLITE_DONE && s != SQLITE_ROW) rc = fail_db(db, s);
    sqlite3_reset(st);
  }
  sqlite3_finalize(st);
  return rc;
}

// The same for 64-bit integers.
uint32_t db_insert_i64(uint64_t h, const uint8_t *sql, size_t sn, uint32_t ncols, const int64_t *v, size_t vn) {
  sqlite3 *db = (sqlite3 *)(uintptr_t)h;
  if (ncols == 0 || vn % ncols) return fail_code(DB_BAD_SHAPE, "the values are not a whole number of rows");
  sqlite3_stmt *st = prepare_insert(db, sql, sn, ncols);
  if (!st) return (uint32_t)last_code;
  size_t rows = vn / ncols;
  uint32_t rc = 0;
  for (size_t r = 0; r < rows && !rc; r++) {
    for (uint32_t c = 0; c < ncols; c++) sqlite3_bind_int64(st, (int)c + 1, (sqlite3_int64)v[c * rows + r]);
    int s = sqlite3_step(st);
    if (s != SQLITE_DONE && s != SQLITE_ROW) rc = fail_db(db, s);
    sqlite3_reset(st);
  }
  sqlite3_finalize(st);
  return rc;
}

// Inserts one text column: row r holds the bytes bytes[offs[r] .. offs[r+1]), so offs has rows + 1 entries, starts at 0
// and ends at bn. The statement has one parameter.
uint32_t db_insert_text(uint64_t h, const uint8_t *sql, size_t sn, const uint8_t *bytes, size_t bn, const uint32_t *offs, size_t on) {
  sqlite3 *db = (sqlite3 *)(uintptr_t)h;
  if (on == 0 || offs[0] != 0 || offs[on - 1] != bn) return fail_code(DB_BAD_SHAPE, "offsets must start at 0 and end at the length");
  for (size_t r = 0; r + 1 < on; r++)
    if (offs[r + 1] < offs[r]) return fail_code(DB_BAD_SHAPE, "offsets go backwards");
  sqlite3_stmt *st = prepare_insert(db, sql, sn, 1);
  if (!st) return (uint32_t)last_code;
  uint32_t rc = 0;
  for (size_t r = 0; r + 1 < on && !rc; r++) {
    const char *p = bytes ? (const char *)bytes + offs[r] : "";
    // SQLITE_STATIC: the buffer stays until this statement is reset, a few lines below.
    sqlite3_bind_text(st, 1, p, (int)(offs[r + 1] - offs[r]), SQLITE_STATIC);
    int s = sqlite3_step(st);
    if (s != SQLITE_DONE && s != SQLITE_ROW) rc = fail_db(db, s);
    sqlite3_reset(st);
  }
  sqlite3_finalize(st);
  return rc;
}

// Makes `dst` a copy of `src`: a clone that shares its pages with `src` where the file system can
// (macOS clonefile, Linux FICLONE), else a byte copy. `dst` must not exist. `force_copy` != 0 skips the clone (the
// tests use it for the fallback). Returns 0 when the copy is a clone, 1 when it is a byte copy, else a code with the
// text (the copy is removed again when it fails part way).
#ifdef _WIN32
static uint32_t copy_bytes(const char *from, const char *to) {
  wchar_t wf[GRAFEL_PATH_MAX], wt[GRAFEL_PATH_MAX];
  char why[256];
  if (!grafel_win_wide(from, wf, GRAFEL_PATH_MAX, 1, why, sizeof why)) return fail_code(1007, "the file to copy cannot be read");
  if (GetFileAttributesW(wf) == INVALID_FILE_ATTRIBUTES) return fail_code(1007, "the file to copy cannot be read");
  if (!grafel_win_wide(to, wt, GRAFEL_PATH_MAX, 1, why, sizeof why)) return fail_code(1008, "the copy cannot be created");
  if (!CopyFileW(wf, wt, TRUE)) return fail_code(1008, "the copy cannot be created");
  return 0;
}
#else
#include <fcntl.h>
#include <errno.h>
#include <unistd.h>
#include <sys/stat.h>
#if defined(__APPLE__)
#include <sys/clonefile.h>
#endif
#if defined(__linux__)
#include <sys/ioctl.h>
#include <linux/fs.h>
#endif

static uint32_t copy_bytes(const char *from, const char *to) {
  int in = open(from, O_RDONLY);
  if (in < 0) return fail_code(1007, "the file to copy cannot be read");
  int out = open(to, O_WRONLY | O_CREAT | O_EXCL, 0644);
  if (out < 0) { close(in); return fail_code(1008, "the copy cannot be created"); }
  static char buf[1 << 20];
  uint32_t rc = 0;
  for (;;) {
    ssize_t n = read(in, buf, sizeof buf);
    if (n < 0) { rc = fail_code(1007, "the file to copy cannot be read"); break; }
    if (n == 0) break;
    ssize_t off = 0;
    while (off < n) {
      ssize_t w = write(out, buf + off, (size_t)(n - off));
      if (w <= 0) { rc = fail_code(1008, "the copy cannot be written"); break; }
      off += w;
    }
    if (rc) break;
  }
  close(in);
  if (close(out) != 0 && !rc) rc = fail_code(1008, "the copy cannot be written");
  if (rc) unlink(to);
  return rc;
}
#endif

uint32_t db_clone(const uint8_t *src, size_t sn, const uint8_t *dst, size_t dn, uint32_t force_copy) {
  if (!src || !dst || sn == 0 || dn == 0 || sn > 4000 || dn > 4000) return fail_code(DB_BAD_ARG, "bad path for a copy");
  char *a = cstring(src, sn), *b = cstring(dst, dn);
  if (!a || !b) { free(a); free(b); return fail_code(SQLITE_NOMEM, "out of memory"); }
  uint32_t rc;
  if (!force_copy) {
#if defined(_WIN32)
    rc = 2;
#elif defined(__APPLE__)
    if (clonefile(a, b, 0) == 0) rc = 0; else rc = 2;
#elif defined(__linux__)
    int in = open(a, O_RDONLY), out = in < 0 ? -1 : open(b, O_WRONLY | O_CREAT | O_EXCL, 0644);
    if (out >= 0 && ioctl(out, FICLONE, in) == 0) rc = 0; else rc = 2;
    if (out >= 0) close(out);
    if (in >= 0) close(in);
    if (rc == 2 && out >= 0) unlink(b);
#else
    rc = 2;
#endif
  } else {
    rc = 2;
  }
  if (rc == 2) {
#ifdef _WIN32
    wchar_t wb[GRAFEL_PATH_MAX]; char why[256];
    if (grafel_win_wide(b, wb, GRAFEL_PATH_MAX, 1, why, sizeof why)) DeleteFileW(wb);
#else
    unlink(b);
#endif
    uint32_t cr = copy_bytes(a, b);
    rc = cr == 0 ? 1 : cr;
  }
  free(a);
  free(b);
  return rc;
}
