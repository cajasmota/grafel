// Windows path comparison for places.same_path.
#ifndef GRAFEL_WIN_H
#define GRAFEL_WIN_H
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#include <wchar.h>
#ifndef GRAFEL_PATH_MAX
#define GRAFEL_PATH_MAX 4096
#endif
#endif
#ifndef GRAFEL_WIN_STATIC
#define GRAFEL_WIN_SAME_PATH
#else
#define GRAFEL_WIN_SAME_PATH static
#endif
GRAFEL_WIN_SAME_PATH uint32_t grafel_win_same_path(const char *a, size_t an, const char *b, size_t bn) {
#ifdef _WIN32
  wchar_t wa[GRAFEL_PATH_MAX], wb[GRAFEL_PATH_MAX];
  if (an >= GRAFEL_PATH_MAX || bn >= GRAFEL_PATH_MAX) return 0;
  int na = MultiByteToWideChar(CP_UTF8, 0, a, (int)an, wa, GRAFEL_PATH_MAX);
  int nb = MultiByteToWideChar(CP_UTF8, 0, b, (int)bn, wb, GRAFEL_PATH_MAX);
  if (na <= 0 || nb <= 0) return an == bn && (an == 0 || memcmp(a, b, an) == 0);
  return CompareStringOrdinal(wa, na, wb, nb, TRUE) == CSTR_EQUAL ? 1u : 0u;
#else
  return an == bn && (an == 0 || memcmp(a, b, an) == 0);
#endif
}
#endif
