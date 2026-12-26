// Windows helpers shared by the C parts: UTF-8 paths to wide paths, with the long-path prefix.
#ifndef TSF_WIN_H
#define TSF_WIN_H
#include <stddef.h>
#include <stdint.h>
#include <string.h>
#ifdef _WIN32
#include <windows.h>
#include <wchar.h>
#include <stdio.h>
#ifndef TSF_PATH_MAX
#define TSF_PATH_MAX 4096
#endif
static int tsf_to_wide(const char *s, wchar_t *out, size_t cap) {
  return MultiByteToWideChar(CP_UTF8, 0, s, -1, out, (int)cap) > 0;
}
static int tsf_from_wide(const wchar_t *s, char *out, size_t cap) {
  return WideCharToMultiByte(CP_UTF8, 0, s, -1, out, (int)cap, NULL, NULL) > 0;
}
static void tsf_win_error(char *buf, size_t n) {
  DWORD e = GetLastError();
  DWORD m = FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS, NULL, e,
                           MAKELANGID(LANG_ENGLISH, SUBLANG_ENGLISH_US), buf, (DWORD)n, NULL);
  if (!m) { snprintf(buf, n, "Windows error %lu", (unsigned long)e); return; }
  while (m && (buf[m - 1] == '\n' || buf[m - 1] == '\r' || buf[m - 1] == ' ')) buf[--m] = 0;
}
// Long paths need the \\?\ prefix for the Win32 calls that still count to MAX_PATH.
static int tsf_long_wide(const wchar_t *in, wchar_t *out, size_t cap) {
  size_t n = wcslen(in);
  if (n < 240 || (n >= 4 && in[0] == '\\' && in[1] == '\\' && in[2] == '?' && in[3] == '\\')) {
    if (n + 1 > cap) return 0;
    wmemcpy(out, in, n + 1);
    return 1;
  }
  int unc = n >= 2 && in[0] == '\\' && in[1] == '\\';
  const wchar_t *pfx = unc ? L"\\\\?\\UNC\\" : L"\\\\?\\";
  const wchar_t *body = unc ? in + 2 : in;
  size_t pn = wcslen(pfx), bn = wcslen(body);
  if (pn + bn + 1 > cap) return 0;
  wmemcpy(out, pfx, pn); wmemcpy(out + pn, body, bn + 1);
  return 1;
}
static void tsf_win_slashes(wchar_t *w) {
  for (; *w; w++) if (*w == L'/') *w = L'\\';
}
static int tsf_win_wide(const char *utf8, wchar_t *out, size_t cap, int long_path, char *why, size_t wn) {
  wchar_t w[TSF_PATH_MAX];
  if (!tsf_to_wide(utf8, w, TSF_PATH_MAX)) { tsf_win_error(why, wn); return 0; }
  tsf_win_slashes(w);
  if (long_path) {
    if (!tsf_long_wide(w, out, cap)) { snprintf(why, wn, "path too long"); return 0; }
    return 1;
  }
  size_t n = wcslen(w);
  if (n + 1 > cap) { snprintf(why, wn, "path too long"); return 0; }
  wmemcpy(out, w, n + 1);
  return 1;
}
// The absolute, normalized UTF-8 form of a path.
static int tsf_win_full(const char *rel, char *out, size_t on, char *why, size_t wn) {
  wchar_t in[TSF_PATH_MAX], full[TSF_PATH_MAX];
  if (!tsf_to_wide(rel, in, TSF_PATH_MAX)) { tsf_win_error(why, wn); return 0; }
  DWORD n = GetFullPathNameW(in, TSF_PATH_MAX, full, NULL);
  if (!n) { tsf_win_error(why, wn); return 0; }
  if (n >= TSF_PATH_MAX) { snprintf(why, wn, "path too long"); return 0; }
  tsf_win_slashes(full);
  if (!tsf_from_wide(full, out, on)) { tsf_win_error(why, wn); return 0; }
  return 1;
}
#endif
#endif
