#!/usr/bin/env python3
"""Measure the `docs` step of `grafel index` on a Terraform project.

The project has root folders with 10 .tf files each and 20 local modules that
many roots call. The step must stay below 150 MB and its memory must not grow
with the number of roots. The emitted Terraform entities and links must match
the program before the root-by-root change."""
import hashlib
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LIMIT_MB = 150
MODULES = 20
CASES = {"1000": 100, "6000": 600}

# Hashes of (entities.facts, links.facts) from the program before the change.
EXPECTED = {
    "1000": (
        "ea4eadf8a0bd32d799386272fcc9cc00b27f1264a4f7777eda980eaa7c370b85",
        "a080403012f7434f9a8e251fd34d5a6869e81923be8a00e974a7427b63152cbe",
    ),
    "6000": (
        "01f0b965ef2981920ba884c76a8973d0f7871b57340b0a850b3af6cf699eb391",
        "fa03e62dbc188a0a2b0330db8a362cc7c2f65d0238effff567e8e757171d5f0c",
    ),
}


def write_if_missing(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def make_project(repo, roots):
    for m in range(MODULES):
        write_if_missing(
            repo / "modules" / f"mod{m:02d}" / "main.tf",
            f'''variable "name" {{ default = "m{m:02d}" }}
resource "aws_sqs_queue" "main" {{
  name = "${{var.name}}-queue"
  redrive_policy = jsonencode({{ deadLetterTargetArn = aws_sqs_queue.dlq.arn }})
}}
resource "aws_sqs_queue" "dlq" {{
  name = "${{var.name}}-dlq"
}}
output "queue_url" {{ value = aws_sqs_queue.main.url }}
''',
        )
    for r in range(roots):
        base = repo / "roots" / f"r{r:04d}"
        mod = r % MODULES
        write_if_missing(
            base / "main.tf",
            f'''variable "env" {{ default = "e{r:04d}" }}
module "q" {{
  source = "../../modules/mod{mod:02d}"
  name = var.env
}}
output "url" {{ value = module.q.queue_url }}
''',
        )
        for j in range(1, 10):
            prev = "aws_sqs_queue.q0" if j > 1 else "aws_sqs_queue.q1"
            write_if_missing(
                base / f"f{j:02d}.tf",
                f'''resource "aws_sqs_queue" "q{j}" {{
  name = "r{r:04d}-q{j}"
  redrive_policy = jsonencode({{ deadLetterTargetArn = {prev}.arn }})
}}
''',
            )


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def measure(repo, out, home, grafel):
    env = os.environ.copy()
    env["GRAFEL_HOME"] = str(home)
    grammars = ROOT / "grammars" / "built"
    if grammars.is_dir():
        env["GRAFEL_GRAMMARS"] = str(grammars)
    p = subprocess.run(
        [str(grafel), "index", str(repo), str(out), "--times"],
        cwd=grafel.parent,
        env=env,
        capture_output=True,
        text=True,
    )
    output = p.stdout + p.stderr
    if p.returncode != 0:
        sys.exit(f"grafel index failed with exit {p.returncode}:\n{output[-1000:]}")
    lines = [l for l in output.splitlines() if l.startswith("time ") and "docs" in l]
    if not lines:
        sys.exit(f"no docs line in --times output:\n{output[-1000:]}")
    peak = max(int(x) for l in lines for x in re.findall(r"peak rss (\d+) MB", l))
    docs = out / "cross" / "docs"
    ents = docs / "entities.facts"
    links = docs / "links.facts"
    if not ents.exists() or not links.exists():
        sys.exit(f"no Terraform docs facts under {docs}")
    return peak, (sha(ents), sha(links))


def check_size(base, name, roots, grafel):
    repo, out, home = base / "repo", base / "out", base / "home"
    repo.mkdir(parents=True)
    make_project(repo, roots)
    subprocess.run(["git", "-C", str(repo), "init", "-q"], check=True)
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    peak, digest = measure(repo, out, home, grafel)
    want = EXPECTED.get(name)
    if want is not None and digest != want:
        sys.exit(
            f"{name}: Terraform entities/links changed\n"
            f"  got  {digest[0]} {digest[1]}\n"
            f"  want {want[0]} {want[1]}"
        )
    if peak > LIMIT_MB:
        sys.exit(f"{name}: docs peak rss {peak} MB over limit {LIMIT_MB} MB")
    print(f"{name}: docs peak rss {peak} MB (limit {LIMIT_MB} MB), "
          f"{roots} roots, {roots * 10 + MODULES} .tf files, "
          f"entities {digest[0][:16]}, links {digest[1][:16]}")
    return peak


def main():
    grafel = ROOT / "grafel"
    if not grafel.exists():
        sys.exit(f"build {grafel} first")
    with tempfile.TemporaryDirectory() as d:
        base = Path(d)
        peaks = {}
        for name, roots in CASES.items():
            peaks[name] = check_size(base / name, name, roots, grafel)
    if peaks["6000"] > peaks["1000"] + 16:
        sys.exit(f"memory grows with roots: {peaks['1000']} MB at 1000 files, {peaks['6000']} MB at 6000 files")


if __name__ == "__main__":
    main()
