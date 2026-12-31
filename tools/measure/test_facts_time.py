#!/usr/bin/env python3
"""Check tools/measure/facts_time.py: changed hash, ratio rules, branches and exits."""
import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MEASURE = Path(__file__).resolve().parent
ROOT = MEASURE.parents[1]
sys.path.insert(0, str(MEASURE))
import facts_time as ft


def run(args, patch_expected=None, patch_program=None, root=ROOT):
    script = root / "tools" / "measure" / "facts_time.py"
    if patch_expected is not None:
        lang, changed = patch_expected
        code = (
            "import sys; sys.path.insert(0, sys.argv[1]); import facts_time as ft; "
            "w0, w1 = ft.EXPECTED[sys.argv[2]]; "
            "ft.EXPECTED[sys.argv[2]] = ((sys.argv[3], w0[1]), w1); "
            "sys.argv = ['facts_time.py', '--language', sys.argv[2]]; ft.main()"
        )
        cmd = [sys.executable, "-c", code, str(root / "tools" / "measure"), lang, changed]
    elif patch_program is not None:
        code = (
            "import sys; sys.path.insert(0, sys.argv[1]); import facts_time as ft; "
            "changed = bool(int(sys.argv[2])); ft.program_changed = lambda: changed; "
            "sys.argv = ['facts_time.py'] + sys.argv[3:]; ft.main()"
        )
        cmd = [
            sys.executable, "-c", code, str(root / "tools" / "measure"),
            "1" if patch_program else "0", *args,
        ]
    else:
        cmd = [sys.executable, str(script), *args]
    return subprocess.run(cmd, cwd=root, capture_output=True, text=True)


def test_changed_hash():
    changed = "0" * 64
    p = run([], patch_expected=("java", changed))
    out = p.stdout + p.stderr
    assert p.returncode == 1, (p.returncode, out)
    assert "java fresh: facts hash differs: got " in out, out
    assert f"expected {changed}" in out, out


def test_ratio_rules():
    assert ft.ratio_failure("java", "fresh", 1.0, 1.0, 0.9) is not None
    assert ft.ratio_failure("java", "fresh", 1.0, 1.0, 1.0) is None
    assert ft.ratio_failure("java", "fresh", 1.0, 0.90, 0.9) is None
    assert ft.ratio_failure("java", "fresh", 1.0, 0.95, 0.9) is not None


def test_program_changed_branches():
    calls = []
    old_changed, old_compared, old_current = (
        ft.program_changed, ft.run_compared, ft.measure_current,
    )
    hashes = {"fresh": ft.EXPECTED["java"][0], "edited": ft.EXPECTED["java"][1]}
    measured = {"fresh": (0.0, 1.0, 0), "edited": (0.0, 1.0, 0)}
    try:
        ft.measure_current = lambda lang, base: (
            calls.append(("current", lang)) or (hashes, measured)
        )
        ft.run_compared = lambda lang, base, ratio: calls.append(("compared", lang, ratio))
        with tempfile.TemporaryDirectory() as d, contextlib.redirect_stdout(io.StringIO()):
            ft.program_changed = lambda: False
            ft.run_language("java", Path(d), 1.0)
            assert calls[-1] == ("current", "java"), calls
            ft.program_changed = lambda: True
            ft.run_language("java", Path(d), 1.0)
            assert calls[-1] == ("compared", "java", 1.0), calls
    finally:
        ft.program_changed, ft.run_compared, ft.measure_current = (
            old_changed, old_compared, old_current,
        )


def test_max_ratio_exits():
    p = run(["--language", "java", "--max-ratio", "0.01"], patch_program=False)
    out = p.stdout + p.stderr
    assert p.returncode == 1, (p.returncode, out)
    assert "above limit" in out, out
    p = run(["--language", "java", "--max-ratio", "1.0"], patch_program=False)
    out = p.stdout + p.stderr
    assert p.returncode == 0, (p.returncode, out)


def git_copy(parent):
    repo = parent / parent.name
    shutil.copytree(
        ROOT, repo,
        ignore=shutil.ignore_patterns(".git", ".blood", "__pycache__", "*.pyc"),
    )
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "core.autocrlf", "false"], check=True)
    subprocess.run(["git", "-C", str(repo), "config", "user.name", "test"], check=True)
    subprocess.run(
        ["git", "-C", str(repo), "config", "user.email", "test"],
        check=True,
    )
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), "commit", "-q", "-m", "test"], check=True)
    build = Path.home() / ".cache" / "grafel-dev" / "build"
    packages = build / ROOT.name / "v1" / "pkgs"
    if packages.is_dir():
        v1 = build / repo.name / "v1"
        v1.mkdir(parents=True, exist_ok=True)
        shutil.copytree(packages, v1 / "pkgs")
    return repo


def changed_status(repo):
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); import facts_time as ft; "
        "print(ft.program_changed())"
    )
    p = subprocess.run(
        [sys.executable, "-c", code, str(repo / "tools" / "measure")],
        cwd=repo, capture_output=True, text=True,
    )
    assert p.returncode == 0, (p.returncode, p.stdout, p.stderr)
    return p.stdout.strip()


def test_changed_tree():
    with tempfile.TemporaryDirectory() as d:
        repo = git_copy(Path(d))
        try:
            assert changed_status(repo) == "False"
            source = repo / "src" / "core" / "text.blood"
            with source.open("a") as f:
                f.write("\n// changed tree for test_facts_time\n")
            assert changed_status(repo) == "True"
            p = run(["--language", "java", "--max-ratio", "1.0"], root=repo)
            out = p.stdout + p.stderr
            assert p.returncode == 0, (p.returncode, out)
            assert "java fresh: before cpu " in out, out
            assert "target 1.0" in out, out
            assert "before and after are HEAD" not in out, out
        finally:
            cache = Path.home() / ".cache" / "grafel-dev" / "build" / repo.name
            shutil.rmtree(cache, ignore_errors=True)


if __name__ == "__main__":
    test_changed_hash()
    test_ratio_rules()
    test_program_changed_branches()
    test_max_ratio_exits()
    test_changed_tree()
    print("all right")
