# Style checks

| Entry | Contents |
|---|---|
| `checkAll.sh` | runs every check below, ruff and codespell |
| `checkWhitespace.sh` | trailing whitespace, tabs, CRLF, final newline (`--fix`) |
| `checkAscii.sh` | ASCII only in code, build and configuration files |
| `checkPaths.sh` | no absolute paths of a person's home or work directory |
| `checkFormat.sh` | clang-format check of C and C++ files |
| `checkDocstrings.py` | `! @file` and `! @brief` Doxygen docstrings in the package and the cases |
| `checkLayout.py` | a `README.md` in every directory; at most three levels |
