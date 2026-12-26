// grafel_rank: BM25 for the word table of graph.db. It is the bm25() of SQLite's FTS5 (fts5Bm25GetData and
// fts5Bm25Function in the amalgamation), with three changes: the idf is ln(1 + (N - df + 0.5) / (df + 0.5)), as in
// src/search_build.blood, with no lower limit; the score is positive, so that a larger score is a better match; and N and
// the average length come from the totals of the searched table, not from FTS5. FTS5 keeps the rows that
// contentless_delete removed in its totals (3,940 rows for 2,782 in an edited file), so its averages drift after an edit.
// k1 1.2 and b 0.75, as ours. The function is registered on a connection by grafel_rank_register, which Blood calls once when the
// connection is opened for questions. Handles are the sqlite3 pointers of db_flat.c.
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include "../../libs/bloody-sqlite/vendor/sqlite/sqlite3.h"

// The FTS5 extension API (Fts5ExtensionApi, fts5_api) is declared in sqlite3.h.

// ---- the ranking ----
#define GRAFEL_K1 1.2
#define GRAFEL_B 0.75

// Per query: the average row length and one idf for each phrase, kept by xSetAuxdata as bm25 keeps them.
typedef struct GpRankData { int nPhrase; double avgdl; double *aIDF; double *aFreq; } GpRankData;

// The totals of the word table: its rows and their tokens, as the searched table has them (the sums of its rows and tokens).
typedef struct GpTotals { sqlite3_int64 nRow; sqlite3_int64 nTok; } GpTotals;

static int grafel_count_cb(const Fts5ExtensionApi *pApi, Fts5Context *pFts, void *pUserData) {
  (void)pApi; (void)pFts;
  (*(sqlite3_int64 *)pUserData)++;
  return SQLITE_OK;
}

static int grafel_rank_data(const Fts5ExtensionApi *pApi, Fts5Context *pFts, GpRankData **ppData) {
  int rc = SQLITE_OK;
  GpRankData *p = (GpRankData *)pApi->xGetAuxdata(pFts, 0);
  if (p) { *ppData = p; return rc; }
  int nPhrase = pApi->xPhraseCount(pFts);
  p = (GpRankData *)sqlite3_malloc64(sizeof(GpRankData) + nPhrase * 2 * sizeof(double));
  if (!p) { *ppData = NULL; return SQLITE_NOMEM; }
  memset(p, 0, sizeof(GpRankData) + nPhrase * 2 * sizeof(double));
  p->nPhrase = nPhrase;
  p->aIDF = (double *)&p[1];
  p->aFreq = &p->aIDF[nPhrase];
  const GpTotals *t = (const GpTotals *)pApi->xUserData(pFts);
  if (!t) { sqlite3_free(p); *ppData = NULL; return SQLITE_ERROR; }
  p->avgdl = t->nRow > 0 ? (double)t->nTok / (double)t->nRow : 0.0;
  for (int i = 0; rc == SQLITE_OK && i < nPhrase; i++) {
    sqlite3_int64 nHit = 0;
    rc = pApi->xQueryPhrase(pFts, i, (void *)&nHit, grafel_count_cb);
    // The one change from bm25: no lower limit on the idf.
    if (rc == SQLITE_OK) p->aIDF[i] = log(1.0 + ((double)t->nRow - (double)nHit + 0.5) / ((double)nHit + 0.5));
  }
  if (rc != SQLITE_OK) { sqlite3_free(p); *ppData = NULL; return rc; }
  rc = pApi->xSetAuxdata(pFts, p, sqlite3_free);
  if (rc != SQLITE_OK) { *ppData = NULL; return rc; }
  *ppData = p;
  return SQLITE_OK;
}

// The BM25 score of the current row for the query's phrases; larger is better.
static int grafel_score(const Fts5ExtensionApi *pApi, Fts5Context *pFts, double *out) {
  GpRankData *p = NULL;
  int nInst = 0;
  int rc = grafel_rank_data(pApi, pFts, &p);
  if (rc == SQLITE_OK) {
    memset(p->aFreq, 0, sizeof(double) * p->nPhrase);
    rc = pApi->xInstCount(pFts, &nInst);
  }
  for (int i = 0; rc == SQLITE_OK && i < nInst; i++) {
    int ip, ic, io;
    rc = pApi->xInst(pFts, i, &ip, &ic, &io);
    if (rc == SQLITE_OK) p->aFreq[ip] += 1.0;
  }
  double D = 0.0;
  if (rc == SQLITE_OK) {
    int nTok = 0;
    rc = pApi->xColumnSize(pFts, -1, &nTok);
    D = (double)nTok;
  }
  if (rc != SQLITE_OK) return rc;
  double score = 0.0;
  for (int i = 0; i < p->nPhrase; i++) {
    double f = p->aFreq[i];
    if (f <= 0.0) continue;
    score += p->aIDF[i] * ((f * (GRAFEL_K1 + 1.0)) / (f + GRAFEL_K1 * (1 - GRAFEL_B + GRAFEL_B * D / p->avgdl)));
  }
  *out = score;
  return SQLITE_OK;
}

// grafel_rank(word): the score of the current row for the query's phrases; larger is better.
static void grafel_rank_fn(const Fts5ExtensionApi *pApi, Fts5Context *pFts, sqlite3_context *pCtx, int nVal, sqlite3_value **apVal) {
  (void)nVal; (void)apVal;
  double score = 0.0;
  int rc = grafel_score(pApi, pFts, &score);
  if (rc != SQLITE_OK) { sqlite3_result_error_code(pCtx, rc); return; }
  sqlite3_result_double(pCtx, score);
}

// grafel_rank_bits(word): the same score as 8 bytes, its double bits, the smallest byte first.
static void grafel_rank_bits_fn(const Fts5ExtensionApi *pApi, Fts5Context *pFts, sqlite3_context *pCtx, int nVal, sqlite3_value **apVal) {
  (void)nVal; (void)apVal;
  double score = 0.0;
  int rc = grafel_score(pApi, pFts, &score);
  if (rc != SQLITE_OK) { sqlite3_result_error_code(pCtx, rc); return; }
  uint64_t u = 0;
  memcpy(&u, &score, sizeof(u));
  unsigned char b[8];
  for (int i = 0; i < 8; i++) b[i] = (unsigned char)(u >> (8 * i));
  sqlite3_result_blob(pCtx, b, 8, SQLITE_TRANSIENT);
}

// grafel_counts(word): how often each phrase of the query stands in the current row, two bytes each, and then the number of
// words of the row in four bytes, the smallest byte first. What a file scores is worked out from it (db_search.blood).
static void grafel_counts_fn(const Fts5ExtensionApi *pApi, Fts5Context *pFts, sqlite3_context *pCtx, int nVal, sqlite3_value **apVal) {
  (void)nVal; (void)apVal;
  int nPhrase = pApi->xPhraseCount(pFts), nInst = 0, nTok = 0;
  if (nPhrase > 64) nPhrase = 64;
  uint32_t n[64] = {0};
  int rc = pApi->xInstCount(pFts, &nInst);
  for (int i = 0; rc == SQLITE_OK && i < nInst; i++) {
    int ip, ic, io;
    rc = pApi->xInst(pFts, i, &ip, &ic, &io);
    if (rc == SQLITE_OK && ip < nPhrase && n[ip] < 65535) n[ip]++;
  }
  if (rc == SQLITE_OK) rc = pApi->xColumnSize(pFts, -1, &nTok);
  if (rc != SQLITE_OK) { sqlite3_result_error_code(pCtx, rc); return; }
  unsigned char b[64 * 2 + 4];
  for (int i = 0; i < nPhrase; i++) { b[2 * i] = (unsigned char)n[i]; b[2 * i + 1] = (unsigned char)(n[i] >> 8); }
  for (int i = 0; i < 4; i++) b[2 * nPhrase + i] = (unsigned char)((uint32_t)nTok >> (8 * i));
  sqlite3_result_blob(pCtx, b, 2 * nPhrase + 4, SQLITE_TRANSIENT);
}

// Registers grafel_rank and grafel_counts on the connection `h` (an sqlite3 pointer, as bsq_open returns it). Returns the SQLite code.
uint32_t grafel_rank_register(uint64_t h) {
  sqlite3 *db = (sqlite3 *)(uintptr_t)h;
  if (!db) return SQLITE_MISUSE;
  GpTotals *t = (GpTotals *)sqlite3_malloc(sizeof(GpTotals));
  if (!t) return SQLITE_NOMEM;
  // The totals now: the sums over the searched table, one row for each file and one for the nodes with no file.
  sqlite3_stmt *q = NULL;
  int rc = sqlite3_prepare_v2(db, "SELECT coalesce(sum(rows), 0), coalesce(sum(tokens), 0) FROM searched", -1, &q, NULL);
  if (rc == SQLITE_OK) {
    if (sqlite3_step(q) == SQLITE_ROW) { t->nRow = sqlite3_column_int64(q, 0); t->nTok = sqlite3_column_int64(q, 1); }
    else rc = SQLITE_ERROR;
  }
  sqlite3_finalize(q);
  if (rc != SQLITE_OK) { sqlite3_free(t); return (uint32_t)rc; }
  sqlite3_stmt *st = NULL;
  rc = sqlite3_prepare_v2(db, "SELECT fts5(?1)", -1, &st, NULL);
  if (rc != SQLITE_OK) { sqlite3_free(t); return (uint32_t)rc; }
  fts5_api *api = NULL;
  rc = sqlite3_bind_pointer(st, 1, (void *)&api, "fts5_api_ptr", NULL);
  if (rc == SQLITE_OK) rc = sqlite3_step(st) == SQLITE_ROW ? SQLITE_OK : SQLITE_ERROR;
  sqlite3_finalize(st);
  if (rc != SQLITE_OK || !api) { sqlite3_free(t); return (uint32_t)(rc != SQLITE_OK ? rc : SQLITE_ERROR); }
  // The totals are the user data of the functions; xDestroy frees each copy with its function.
  GpTotals *t2 = (GpTotals *)sqlite3_malloc(sizeof(GpTotals));
  if (!t2) { sqlite3_free(t); return SQLITE_NOMEM; }
  *t2 = *t;
  rc = api->xCreateFunction(api, "grafel_rank", t, grafel_rank_fn, sqlite3_free);
  if (rc != SQLITE_OK) { sqlite3_free(t); sqlite3_free(t2); return (uint32_t)rc; }
  rc = api->xCreateFunction(api, "grafel_rank_bits", t2, grafel_rank_bits_fn, sqlite3_free);
  if (rc != SQLITE_OK) { sqlite3_free(t2); return (uint32_t)rc; }
  rc = api->xCreateFunction(api, "grafel_counts", NULL, grafel_counts_fn, NULL);
  return (uint32_t)rc;
}
