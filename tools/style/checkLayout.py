"""! @file checkLayout.py
@brief Every directory of the code has a README.md, and none is deeper than three levels.

Hidden directories, build and documentation outputs, caches and package metadata are
skipped, and so are the generated results and test-suite pages. Usage: python3 checkLayout.py [repository root]
"""

import sys
from pathlib import Path

## Largest number of directory levels below the repository root.
MAX_DEPTH = 3

## Directory names that are never checked.
SKIP_NAMES = {"__pycache__", "_build", "doxygen", "build", "lib"}

## Directories, relative to the root, that a command generates.
GENERATED_DIRS = (("docs", "results"), ("docs", "cases", "sdmRegression"))


def skipped(path, root):
  """! @brief True for hidden, generated or cache directories."""
  parts = path.relative_to(root).parts
  if any(parts[: len(e)] == e for e in GENERATED_DIRS):
    return True
  return any(p.startswith(".") or p in SKIP_NAMES or p.endswith(".egg-info") for p in parts)


def main(root):
  """! @brief Check every directory; print the problems; return 1 if there are any."""
  root = Path(root).resolve()
  problems = []
  for d in sorted(p for p in root.rglob("*") if p.is_dir() and not skipped(p, root)):
    depth = len(d.relative_to(root).parts)
    if depth > MAX_DEPTH:
      problems.append(f"{d.relative_to(root)}: {depth} levels deep (at most {MAX_DEPTH})")
    if not (d / "README.md").exists():
      problems.append(f"{d.relative_to(root)}: no README.md")
  for p in problems:
    print(p)
  print(f"{len(problems)} layout problems")
  return 1 if problems else 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
