#!/usr/bin/env python3
"""Makes dist/windows-check.zip from dist/windows-x64: one folder to copy to a Windows machine.

  python3 tools/check-windows.py             makes the zip from dist/windows-x64
  python3 tools/check-windows.py --only-zip  makes it even before a Windows build exists, from ./grafel and the
                                             host grammars (checks the layout of the zip on a Mac or Linux host)
"""
import os, shutil, sys, zipfile
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGE = os.path.join(ROOT, "dist", "windows-x64")
OUT = os.path.join(ROOT, "dist", "windows-check.zip")

CHECK_CMD = ("@echo off\r\n"
             "setlocal EnableExtensions\r\n"
             "set \"ROOT=%~dp0\"\r\n"
             "cd /d \"%ROOT%\"\r\n"
             "if not exist \"%ROOT%python\\python.exe\" (\r\n"
             "  echo windows: python\\python.exe is missing; put Python 3 for Windows in the folder python\r\n"
             "  exit /b 1\r\n"
             ")\r\n"
             "where git >nul 2>nul\r\n"
             "if errorlevel 1 (\r\n"
             "  echo windows: git was not found in PATH; install Git for Windows and run again\r\n"
             "  exit /b 1\r\n"
             ")\r\n"
             "\"%ROOT%python\\python.exe\" \"%ROOT%tools\\check_windows_run.py\"\r\n"
             "exit /b %ERRORLEVEL%\r\n")


def add_bytes(zf, arc, data, mode=0o644):
    info = zipfile.ZipInfo(arc, date_time=(2020, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = (mode & 0xFFFF) << 16
    zf.writestr(info, data)


def add_file(zf, full, arc, executable=False):
    info = zipfile.ZipInfo(arc, date_time=(2020, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = ((0o755 if executable else 0o644) & 0xFFFF) << 16
    with open(full, "rb") as src, zf.open(info, "w") as dst:
        shutil.copyfileobj(src, dst, 1 << 20)


def add_tree(zf, src, arc, skip=()):
    if not os.path.isdir(src):
        raise SystemExit("check-windows: missing folder: %s" % src)
    for d, ds, fs in os.walk(src):
        ds[:] = sorted(x for x in ds if x not in ("__pycache__", ".git"))
        rel = os.path.relpath(d, src)
        prefix = arc if rel == "." else arc + "/" + rel.replace(os.sep, "/")
        if rel == "." and skip:
            ds[:] = [x for x in ds if x not in skip]
        for f in sorted(fs):
            if f in skip or f.endswith(".pyc") or f == "grammar.digest":
                continue
            add_file(zf, os.path.join(d, f), prefix + "/" + f)


def main(a):
    only_zip = "--only-zip" in a
    bad = [x for x in a if x != "--only-zip"]
    if bad:
        print("check-windows: unknown argument: %s" % " ".join(bad), file=sys.stderr)
        return 2
    stage_exe = os.path.join(STAGE, "grafel.exe")
    if os.path.isfile(stage_exe):
        exe = stage_exe
        grammars = os.path.join(STAGE, "grammars", "built")
        rules = os.path.join(STAGE, "rules")
        license_file = os.path.join(STAGE, "LICENSE")
    elif only_zip and os.path.isfile(os.path.join(ROOT, "grafel")):
        exe = os.path.join(ROOT, "grafel")
        grammars = os.path.join(ROOT, "grammars", "built")
        rules = os.path.join(ROOT, "rules")
        license_file = os.path.join(ROOT, "LICENSE")
        print("check-windows: dist/windows-x64 is not built; zipping the host build for a layout check", file=sys.stderr)
    else:
        print("check-windows: dist/windows-x64/grafel.exe is missing; run tools/build-windows.sh first", file=sys.stderr)
        return 2
    for p in (grammars, rules, os.path.join(ROOT, "examples"),
              os.path.join(ROOT, "tools", "examples.py"),
              os.path.join(ROOT, "tools", "check_windows_run.py")):
        if not os.path.exists(p):
            print("check-windows: missing: %s" % p, file=sys.stderr)
            return 2
    os.makedirs(os.path.join(ROOT, "dist"), exist_ok=True)
    tmp = OUT + ".tmp"
    if os.path.exists(tmp):
        os.remove(tmp)
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zf:
        add_file(zf, exe, "grafel.exe", executable=True)
        add_tree(zf, grammars, "grammars/built", skip=("test-broken",))
        add_tree(zf, rules, "rules")
        add_tree(zf, os.path.join(ROOT, "examples"), "examples")
        add_file(zf, os.path.join(ROOT, "tools", "examples.py"), "tools/examples.py")
        add_file(zf, os.path.join(ROOT, "tools", "check_windows_run.py"), "tools/check_windows_run.py")
        add_bytes(zf, "check.cmd", CHECK_CMD.encode("ascii"), mode=0o644)
        if os.path.isfile(license_file):
            add_file(zf, license_file, "LICENSE")
    os.replace(tmp, OUT)
    n = 0
    with zipfile.ZipFile(OUT) as zf:
        n = len(zf.namelist())
    print("check-windows: %s (%d files, %d bytes)" % (os.path.relpath(OUT, ROOT), n, os.path.getsize(OUT)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
