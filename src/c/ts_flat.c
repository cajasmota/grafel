// The only C we write. Parses one file, runs the query, and hands back flat arrays of u32.
// Blood never sees a tree-sitter pointer except the opaque handle.
// No grammar is linked in: each one is a shared library opened from its pack folder.
#include <dlfcn.h>
#include <ctype.h>
#include <errno.h>
#include <limits.h>
#include <pthread.h>
#include <sys/resource.h>
#include <sys/stat.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <tree_sitter/api.h>

#ifdef __APPLE__
#define st_ctim st_ctimespec
#define LIB_SUFFIX ".dylib"
#else
#define LIB_SUFFIX ".so"
#endif

typedef struct { void *lib; const TSLanguage *lang; TSParser *parser; TSQuery *query; TSQueryCursor *cursor;
  uint32_t *nodes, n_nodes, cap_nodes, *caps, n_caps, cap_caps; const void **ids; uint32_t *slots, cap_slots; uint16_t *kind;
  // For a query that only lists kinds of nodes: capture number plus one for each kind, else NULL. See node_list.
  uint16_t *listed; uint32_t n_listed;
  // What this handle was made from: the library file as it was, the symbol and the query.
  char *path, *key; size_t key_len; dev_t dev; ino_t ino; off_t size; struct timespec changed; } H;

// Compiling the query costs about as much as parsing 100 small files, and the callers open a parser for every batch.
// So a closed handle is kept idle and given to the next open of the same library and query. At most IDLE of them are
// kept, one more than the most workers ever hold at once would ask for.
#define IDLE 12
static H *idle[IDLE];
static pthread_mutex_t idle_lock = PTHREAD_MUTEX_INITIALIZER;

static void destroy(H *h) {
  ts_query_cursor_delete(h->cursor); ts_query_delete(h->query); ts_parser_delete(h->parser);
  free(h->nodes); free(h->caps); free(h->ids); free(h->slots); free(h->kind); free(h->listed); free(h->path); free(h->key);
  dlclose(h->lib); // last: the parser and query above point into the library
  free(h);
}

static H *take_idle(const char *path, const struct stat *st, const char *key, size_t key_len) {
  H *found = NULL;
  pthread_mutex_lock(&idle_lock);
  for (int i = 0; i < IDLE; i++) {
    H *h = idle[i];
    if (h && h->dev == st->st_dev && h->ino == st->st_ino && h->size == st->st_size &&
        h->changed.tv_sec == st->st_ctim.tv_sec && h->changed.tv_nsec == st->st_ctim.tv_nsec &&
        h->key_len == key_len && !memcmp(h->key, key, key_len) && !strcmp(h->path, path)) { idle[i] = NULL; found = h; break; }
  }
  pthread_mutex_unlock(&idle_lock);
  return found;
}

// A grammar can give several symbols one name: a keyword and a node, or a hidden and a visible node.
// Everything outside compares names, so each symbol becomes the first one with the same name.
static uint16_t *first_kinds(const TSLanguage *l) {
  uint32_t n = ts_language_symbol_count(l); uint16_t *k = malloc((size_t)(n ? n : 1) * sizeof *k);
  for (uint32_t i = 0; i < n; i++) {
    const char *a = ts_language_symbol_name(l, (TSSymbol)i); uint32_t j = 0;
    for (; j < i; j++) { const char *b = ts_language_symbol_name(l, (TSSymbol)j); if (a && b && !strcmp(a, b)) break; }
    k[i] = (uint16_t)j;
  }
  return k;
}

// The kind of pattern a walk of the tree answers as well as the query cursor, and far cheaper: every pattern is one
// named node with one capture and nothing else, `(kind) @name`, each kind once. Then the captures are the listed
// nodes in preorder. query.scm stays the place where the names are written; any other query runs as a query.
static void node_list(H *h, const char *q, size_t n) {
  uint32_t kinds = ts_language_symbol_count(h->lang), patterns = ts_query_pattern_count(h->query);
  uint16_t *listed = calloc(kinds ? kinds : 1, sizeof *listed);
  uint32_t seen = 0; size_t i = 0;
  while (listed) {
    while (i < n && (q[i] == ' ' || q[i] == '\n' || q[i] == '\t' || q[i] == '\r' || q[i] == ';'))
      if (q[i++] == ';') while (i < n && q[i] != '\n') i++;
    if (i == n) break;
    if (q[i++] != '(') goto other;
    size_t name = i; while (i < n && (isalnum((unsigned char)q[i]) || q[i] == '_')) i++;
    size_t len = i - name;
    if (!len || (len == 1 && q[name] == '_') || i + 3 > n || memcmp(q + i, ") @", 3)) goto other;
    i += 3;
    size_t cap = i; while (i < n && (isalnum((unsigned char)q[i]) || q[i] == '_' || q[i] == '.')) i++;
    if (i == cap) goto other;
    uint32_t capture = UINT32_MAX;
    for (uint32_t c = 0; c < ts_query_capture_count(h->query); c++) {
      uint32_t l = 0; const char *s = ts_query_capture_name_for_id(h->query, c, &l);
      if (l == i - cap && !memcmp(s, q + cap, l)) capture = c;
    }
    if (capture == UINT32_MAX) goto other;
    bool found = false;
    for (uint32_t s = 0; s < kinds; s++) {
      const char *a = ts_language_symbol_name(h->lang, (TSSymbol)s);
      if (!a || strlen(a) != len || memcmp(a, q + name, len)) continue;
      TSSymbolType type = ts_language_symbol_type(h->lang, (TSSymbol)s);
      if (type == TSSymbolTypeSupertype) goto other; // it matches its subtypes
      if (type != TSSymbolTypeRegular) continue;
      if (listed[h->kind[s]] && listed[h->kind[s]] != capture + 1) goto other;
      listed[h->kind[s]] = (uint16_t)(capture + 1); found = true;
    }
    if (!found) goto other;
    seen++;
  }
  // Anything after a pattern that the scan took for a new one is counted by tree-sitter differently.
  if (!listed || seen != patterns) goto other;
  h->listed = listed; h->n_listed = kinds; return;
other:
  free(listed);
}

#define NODE 8   // kind | field<<16, start, end, row, end_row, parent, next, flags
#define CAP 3    // match number, capture index, node index

static uint32_t hash(const void *p) { uint64_t x = (uint64_t)p; x ^= x >> 33; x *= 0xff51afd7ed558ccdULL; x ^= x >> 33; return (uint32_t)x; }

static uint32_t put(const char *s, uint32_t len, uint8_t *out, size_t n) { if (!s) return 0; if (len > n) len = (uint32_t)n; memcpy(out, s, len); return len; }

// err[0]: 1 cannot load, 2 symbol missing, 3 grammar version refused, 4 bad query.
// err[1]: the grammar version (3), the query error (4) or the message length (1). err[2]: query byte offset.
static uint64_t refuse(H *h, uint32_t *err, uint32_t what) {
  err[0] = what;
  if (h->parser) ts_parser_delete(h->parser);
  if (h->lib) dlclose(h->lib);
  free(h->path); free(h->key); free(h); return 0;
}
static uint64_t no_load(H *h, uint32_t *err, const char *why, uint8_t *msg, size_t mn) {
  if (!why) why = "unknown error";
  err[1] = put(why, (uint32_t)strlen(why), msg, mn);
  return refuse(h, err, 1);
}

// `base` is the library path without its suffix. Every handle holds its own dlopen reference, so the
// library stays loaded while any handle uses it. dlopen, dlclose and dlerror are safe between threads.
uint64_t tsf_open(const uint8_t *base, size_t bn, const uint8_t *sym, size_t sn, const uint8_t *q, size_t qn,
                  uint32_t *err, size_t en, uint8_t *msg, size_t mn) {
  if (en < 3) return 0;
  H *h = calloc(1, sizeof(H));
  char rel[PATH_MAX], full[PATH_MAX], name[128];
  int pn = snprintf(rel, sizeof rel, "%.*s%s", (int)bn, (const char *)base, LIB_SUFFIX);
  if (bn >= PATH_MAX || pn < 0 || pn >= (int)sizeof rel) return no_load(h, err, "path too long", msg, mn);
  if (!realpath(rel, full)) return no_load(h, err, strerror(errno), msg, mn);
  struct stat st;
  if (stat(full, &st)) return no_load(h, err, strerror(errno), msg, mn);
  // The symbol, a zero, the query.
  if (sn >= sizeof name) return refuse(h, err, 2);
  size_t key_len = sn + 1 + qn;
  char *key = malloc(key_len);
  if (!key) return no_load(h, err, "out of memory", msg, mn);
  memcpy(key, sym, sn); key[sn] = 0; memcpy(key + sn + 1, q, qn);
  H *kept = take_idle(full, &st, key, key_len);
  if (kept) { free(key); free(h); return (uint64_t)kept; }
  h->path = strdup(full); h->key = key; h->key_len = key_len;
  h->dev = st.st_dev; h->ino = st.st_ino; h->size = st.st_size; h->changed = st.st_ctim;
  h->lib = dlopen(full, RTLD_NOW | RTLD_LOCAL);
  if (!h->lib) return no_load(h, err, dlerror(), msg, mn);
  memcpy(name, sym, sn); name[sn] = 0;
  const TSLanguage *(*language)(void) = (const TSLanguage *(*)(void))dlsym(h->lib, name);
  if (!language) return refuse(h, err, 2);
  h->lang = language();
  if (!h->lang) return no_load(h, err, "the grammar function returned nothing", msg, mn);
  h->parser = ts_parser_new();
  if (!ts_parser_set_language(h->parser, h->lang)) {
    err[1] = ts_language_abi_version(h->lang);
    return refuse(h, err, 3);
  }
  uint32_t off = 0; TSQueryError e = TSQueryErrorNone;
  h->query = ts_query_new(h->lang, (const char *)q, (uint32_t)qn, &off, &e);
  if (!h->query) { err[1] = (uint32_t)e; err[2] = off; return refuse(h, err, 4); }
  h->cursor = ts_query_cursor_new();
  h->kind = first_kinds(h->lang);
  node_list(h, (const char *)q, qn);
  return (uint64_t)h;
}
uint32_t tsf_abi_readable(uint32_t v) { return v >= TREE_SITTER_MIN_COMPATIBLE_LANGUAGE_VERSION && v <= TREE_SITTER_LANGUAGE_VERSION; }

typedef struct { const char *src; uint32_t len; } Buf;
static const char *read_buf(void *p, uint32_t at, TSPoint pos, uint32_t *n) {
  const Buf *b = p; (void)pos;
  if (at >= b->len) { *n = 0; return ""; }
  *n = b->len - at; return b->src + at;
}

typedef struct { uint64_t deadline; bool expired; } Limit;
static uint64_t now_ns(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return (uint64_t)t.tv_sec * 1000000000u + (uint64_t)t.tv_nsec; }
// Returning true cancels the parse or the query.
static bool past(Limit *l) { if (now_ns() >= l->deadline) l->expired = true; return l->expired; }
static bool over_limit(TSParseState *s) { return past(s->payload); }
static bool query_over_limit(TSQueryCursorState *s) { return past(s->payload); }

// The error symbol is outside the table and keeps its number.
static uint32_t kind_of(const H *h, TSSymbol s) { return s < ts_language_symbol_count(h->lang) ? h->kind[s] : s; }

static uint32_t *put_capture(H *h) {
  if (h->n_caps == h->cap_caps) { h->cap_caps = h->cap_caps ? h->cap_caps * 2 : 1024; h->caps = realloc(h->caps, (size_t)h->cap_caps * CAP * 4); }
  return h->caps + (size_t)h->n_caps++ * CAP;
}

// counts: nodes, captures, has_error. Returns 0 on success, 2 over the time limit, 1 or 3 other failures.
uint32_t tsf_parse(uint64_t hh, const uint8_t *src, size_t n, uint32_t limit_ms, uint32_t *counts, size_t cn) {
  H *h = (H *)hh; if (cn < 3 || n > UINT32_MAX) return 1;
  Buf buf = { (const char *)src, (uint32_t)n };
  Limit limit = { now_ns() + (uint64_t)limit_ms * 1000000u, false };
  TSInput input = { .payload = &buf, .read = read_buf, .encoding = TSInputEncodingUTF8 };
  TSParseOptions options = { .payload = &limit, .progress_callback = over_limit };
  TSTree *t = ts_parser_parse_with_options(h->parser, NULL, input, options);
  // A parse stopped while it balanced the tree leaves the parser saying it has a parse to resume, and
  // ts_parser_reset does not clear that: the next parse fails an assertion (SIGABRT). So the parser is replaced.
  if (!t) {
    ts_parser_delete(h->parser);
    h->parser = ts_parser_new();
    if (!h->parser || !ts_parser_set_language(h->parser, h->lang)) return 3;
    return limit.expired ? 2 : 3;
  }
  TSNode root = ts_tree_root_node(t);
  h->n_nodes = h->n_caps = 0;
  uint32_t total = ts_node_descendant_count(root);
  if (total > h->cap_nodes) { h->cap_nodes = total * 2; h->nodes = realloc(h->nodes, (size_t)h->cap_nodes * NODE * 4); h->ids = realloc(h->ids, (size_t)h->cap_nodes * sizeof(void *)); }
  uint32_t want = 64; while (want < total * 2) want <<= 1;
  if (want > h->cap_slots) { h->cap_slots = want; h->slots = realloc(h->slots, (size_t)want * 4); }
  if (!h->listed) memset(h->slots, 0, (size_t)want * 4);
  TSTreeCursor c = ts_tree_cursor_new(root); uint32_t parent = UINT32_MAX;
  for (;;) {
    TSNode x = ts_tree_cursor_current_node(&c); uint32_t i = h->n_nodes++; uint32_t *r = h->nodes + (size_t)i * NODE;
    r[0] = kind_of(h, ts_node_symbol(x)) | (uint32_t)ts_tree_cursor_current_field_id(&c) << 16;
    r[1] = ts_node_start_byte(x); r[2] = ts_node_end_byte(x); r[3] = ts_node_start_point(x).row; r[4] = ts_node_end_point(x).row;
    r[5] = parent; r[6] = i + 1;
    r[7] = (ts_node_is_named(x) ? 1 : 0) | (ts_node_is_extra(x) ? 2 : 0);
    if (h->listed) {
      uint32_t k = r[0] & 0xffff, name = k < h->n_listed ? h->listed[k] : 0;
      if (name && (r[7] & 1)) { uint32_t *o = put_capture(h); o[0] = h->n_caps - 1; o[1] = name - 1; o[2] = i; }
    } else {
      h->ids[i] = x.id; uint32_t s = hash(x.id) & (want - 1); while (h->slots[s]) s = (s + 1) & (want - 1); h->slots[s] = i + 1;
    }
    if (ts_tree_cursor_goto_first_child(&c)) { parent = i; continue; }
    while (!ts_tree_cursor_goto_next_sibling(&c)) {
      if (!ts_tree_cursor_goto_parent(&c)) goto walked;
      h->nodes[(size_t)parent * NODE + 6] = h->n_nodes; parent = h->nodes[(size_t)parent * NODE + 5];
    }
  }
walked:
  ts_tree_cursor_delete(&c);
  if (h->listed) goto done;
  // The same deadline as the parse. The cursor keeps a pointer to these options while matching.
  TSQueryCursorOptions within = { .payload = &limit, .progress_callback = query_over_limit };
  ts_query_cursor_exec_with_options(h->cursor, h->query, root, &within);
  TSQueryMatch m; uint32_t mi = 0;
  while (ts_query_cursor_next_match(h->cursor, &m)) {
    for (uint16_t k = 0; k < m.capture_count; k++) {
      const void *id = m.captures[k].node.id; uint32_t s = hash(id) & (want - 1);
      while (h->slots[s] && h->ids[h->slots[s] - 1] != id) s = (s + 1) & (want - 1);
      uint32_t *r = put_capture(h); r[0] = mi; r[1] = m.captures[k].index; r[2] = h->slots[s] - 1;
    }
    mi++;
  }
  // A cancelled query looks like a finished one; never hand back the shorter list.
  if (limit.expired) { ts_tree_delete(t); return 2; }
done:
  counts[0] = h->n_nodes; counts[1] = h->n_caps; counts[2] = ts_node_has_error(root);
  ts_tree_delete(t);
  return 0;
}
void tsf_take(uint64_t hh, uint32_t *nodes, size_t nn, uint32_t *caps, size_t cn) {
  H *h = (H *)hh; size_t a = (size_t)h->n_nodes * NODE, b = (size_t)h->n_caps * CAP;
  memcpy(nodes, h->nodes, (nn < a ? nn : a) * 4); if (b) memcpy(caps, h->caps, (cn < b ? cn : b) * 4);
}
uint32_t tsf_kind_count(uint64_t h) { return ts_language_symbol_count(((H *)h)->lang); }
uint32_t tsf_field_count(uint64_t h) { return ts_language_field_count(((H *)h)->lang); }
uint32_t tsf_capture_count(uint64_t h) { return ts_query_capture_count(((H *)h)->query); }
uint32_t tsf_kind_name(uint64_t h, uint32_t i, uint8_t *o, size_t n) { const char *s = ts_language_symbol_name(((H *)h)->lang, (TSSymbol)i); return put(s, s ? (uint32_t)strlen(s) : 0, o, n); }
uint32_t tsf_field_name(uint64_t h, uint32_t i, uint8_t *o, size_t n) { const char *s = ts_language_field_name_for_id(((H *)h)->lang, (TSFieldId)i); return put(s, s ? (uint32_t)strlen(s) : 0, o, n); }
uint32_t tsf_capture_name(uint64_t h, uint32_t i, uint8_t *o, size_t n) { uint32_t l = 0; const char *s = ts_query_capture_name_for_id(((H *)h)->query, i, &l); return put(s, l, o, n); }
// Whether `src` holds one of the texts of `list`, each ending in a zero byte. One pass: a place whose first two bytes
// begin no text costs a table lookup.
uint32_t tsf_names(const uint8_t *src, size_t n, const uint8_t *list, size_t ln) {
  uint8_t first[8192] = {0};
  for (size_t i = 0, len; i < ln; i += len + 1) {
    len = strnlen((const char *)list + i, ln - i);
    if (len == 0) return 1;
    if (len == 1) { if (memchr(src, list[i], n)) return 1; continue; }
    unsigned two = (unsigned)list[i] << 8 | list[i + 1];
    first[two >> 3] |= (uint8_t)(1u << (two & 7));
  }
  for (size_t at = 0; at + 1 < n; at++) {
    unsigned two = (unsigned)src[at] << 8 | src[at + 1];
    if (!(first[two >> 3] & (1u << (two & 7)))) continue;
    for (size_t i = 0, len; i < ln; i += len + 1) {
      len = strnlen((const char *)list + i, ln - i);
      if (len <= n - at && !memcmp(src + at, list + i, len)) return 1;
    }
  }
  return 0;
}

// For `grafel index --times`. out[0]: CPU time of this process and of the programs it waited for, in nanoseconds.
// out[1]: the peak resident size of this process, in bytes.
void tsf_usage(uint64_t *out, size_t n) {
  struct rusage self, children;
  if (n < 2 || getrusage(RUSAGE_SELF, &self) || getrusage(RUSAGE_CHILDREN, &children)) return;
  const struct rusage *both[2] = { &self, &children };
  uint64_t ns = 0;
  for (int i = 0; i < 2; i++)
    ns += (uint64_t)(both[i]->ru_utime.tv_sec + both[i]->ru_stime.tv_sec) * 1000000000u
        + (uint64_t)(both[i]->ru_utime.tv_usec + both[i]->ru_stime.tv_usec) * 1000u;
  out[0] = ns;
#ifdef __APPLE__
  out[1] = (uint64_t)self.ru_maxrss;
#else
  out[1] = (uint64_t)self.ru_maxrss * 1024u;
#endif
}

void tsf_close(uint64_t hh) {
  H *h = (H *)hh;
  pthread_mutex_lock(&idle_lock);
  for (int i = 0; h && i < IDLE; i++) if (!idle[i]) { idle[i] = h; h = NULL; }
  pthread_mutex_unlock(&idle_lock);
  if (h) destroy(h);
}
