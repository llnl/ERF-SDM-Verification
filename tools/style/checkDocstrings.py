"""! @file checkDocstrings.py
@brief Every module, class and function has a Doxygen docstring; every test has a description.

Package, study and documentation code (sdmVerify/, cases/, docs/_ext/): module docstrings start
with "! @file" and class and function docstrings with "! @brief". Tests (tests/): every
function whose name starts with "test" has a docstring.
Usage: python3 checkDocstrings.py [repository root]
"""

import ast
import sys
from pathlib import Path

## Directories whose code needs Doxygen docstrings.
DOXYGEN_DIRS = ("sdmVerify", "cases", "docs/_ext")


def docstringOf(node):
  """! @brief Docstring of a module, class or function node, or None."""
  return ast.get_docstring(node, clean=False)


def checkDoxygenFile(path):
  """! @brief Problems with the Doxygen docstrings of one file."""
  tree = ast.parse(path.read_text(), filename=str(path))
  problems = []
  doc = docstringOf(tree)
  if not doc or not doc.startswith("! @file"):
    problems.append(f"{path}: module docstring must start with '! @file'")
  for node in ast.walk(tree):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
      doc = docstringOf(node)
      if not doc or not doc.startswith("! @brief"):
        problems.append(f"{path}:{node.lineno}: '{node.name}' needs a docstring starting with '! @brief'")
  return problems


def checkTestFile(path):
  """! @brief Problems with the descriptions of the tests of one file."""
  tree = ast.parse(path.read_text(), filename=str(path))
  return [
    f"{path}:{node.lineno}: test '{node.name}' needs a docstring"
    for node in ast.walk(tree)
    if isinstance(node, ast.FunctionDef) and node.name.startswith("test") and not docstringOf(node)
  ]


def main(root):
  """! @brief Check every file; print the problems; return 1 if there are any."""
  root = Path(root)
  problems = []
  for d in DOXYGEN_DIRS:
    for path in sorted((root / d).rglob("*.py")):
      problems += checkDoxygenFile(path)
  for path in sorted((root / "tests").rglob("test_*.py")):
    problems += checkTestFile(path)
  for p in problems:
    print(p)
  print(f"{len(problems)} docstring problems")
  return 1 if problems else 0


if __name__ == "__main__":
  sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "."))
