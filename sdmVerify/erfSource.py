"""! @file erfSource.py
@brief ERF sources at one commit: resolving the commit, cloning it, and the cycle manifest.

A cycle pins one ERF commit. Each machine clones it, with its submodules, into
{scratch}/sources/ERF-{sha12}; machines that share a scratch directory share the clone. The
clone goes into a temporary directory first and is renamed when complete, so that a clone
that was interrupted is never used. The manifest records the commit, the submodule commits,
this repository's commit and the hashes of the profiles and cases that the cycle used; each
machine writes the submodule commits of its clone to submodules.{machine}.yaml beside it.
"""

import hashlib
import os
import shutil
import socket
import subprocess
import time
from pathlib import Path

import yaml

from . import __version__
from .config import REPO_ROOT
from .cycleState import writeAtomic


def git(*args, cwd=None):
  """! @brief Run git and return its standard output.
  @param args git arguments
  @param cwd directory to run in
  @return output, stripped
  """
  result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
  if result.returncode != 0:
    raise RuntimeError(f"git {' '.join(args)} failed: {result.stderr.strip()}")
  return result.stdout.strip()


def resolveCommit(repository, ref):
  """! @brief The full SHA of a branch, a tag or a SHA in a remote repository.
  @param repository URL of the repository
  @param ref branch, tag, or full SHA
  @return full SHA
  """
  if len(ref) == 40 and all(c in "0123456789abcdef" for c in ref):
    return ref
  output = git("ls-remote", repository, ref)
  if not output:
    raise RuntimeError(f"{repository} has no ref {ref}")
  return output.split()[0]


def sourceDir(scratch, sha):
  """! @brief The source directory of a commit.
  @param scratch scratch directory of the machine
  @param sha full SHA
  @return the Path
  """
  return Path(scratch) / "sources" / f"ERF-{sha[:12]}"


def cloneCommit(repository, sha, scratch):
  """! @brief Clone ERF at a commit with all submodules, unless the clone exists.
  @param repository URL of the repository
  @param sha full SHA
  @param scratch scratch directory of the machine
  @return the source directory
  """
  target = sourceDir(scratch, sha)
  if (target / ".clone-complete").is_file():
    return target
  partial = target.with_name(f".{target.name}.{socket.gethostname()}.{os.getpid()}.partial")
  partial.parent.mkdir(parents=True, exist_ok=True)
  try:
    git("clone", "--filter=blob:none", "--no-checkout", repository, str(partial))
    git("checkout", "--quiet", sha, cwd=partial)
    git("submodule", "update", "--init", "--recursive", "--quiet", cwd=partial)
    (partial / ".clone-complete").write_text(f"{sha}\n")
    partial.rename(target)
  except OSError:
    if not (target / ".clone-complete").is_file():
      raise
  finally:
    if partial.exists():
      shutil.rmtree(partial)
  return target


def submoduleCommits(source):
  """! @brief The commit of every submodule of a clone.
  @param source source directory
  @return dictionary from submodule path to SHA
  """
  commits = {}
  for line in git("submodule", "status", "--recursive", cwd=source).splitlines():
    words = line.lstrip("+- U").split()
    if len(words) >= 2:
      commits[words[1]] = words[0]
  return commits


def fileHash(path):
  """! @brief SHA-256 of a file, short form.
  @param path file
  @return the first 16 hexadecimal digits
  """
  return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:16]


def repositoryCommit():
  """! @brief The commit of this repository, with "+dirty" when it has local changes.
  @return SHA, or "unknown" outside a git clone
  """
  try:
    sha = git("rev-parse", "HEAD", cwd=REPO_ROOT)
    dirty = git("status", "--porcelain", "--untracked-files=no", cwd=REPO_ROOT)
  except RuntimeError:
    return "unknown"
  return sha + ("+dirty" if dirty else "")


def writeManifest(cycle_dir, site, sha, ref, cases, machines, mode):
  """! @brief Write the manifest of a new cycle.
  @param cycle_dir directory of the cycle
  @param site Site
  @param sha ERF commit
  @param ref ref the commit was resolved from
  @param cases Cases of the cycle
  @param machines names of the machines of the cycle
  @param mode test (members against the baselines) or baseline (members for a new baseline)
  @return path of the manifest
  """
  manifest = {
    "erf": {"repository": site.erf_repository, "ref": ref, "sha": sha},
    "mode": mode,
    "workflow": {"version": __version__, "commit": repositoryCommit()},
    "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
    "machines": {m: {"profile_hash": fileHash(REPO_ROOT / "machines" / m / "profile.yaml")} for m in machines},
    "cases": {c.name: {"layer": c.layer, "hash": fileHash(c.directory / "case.yaml")} for c in cases},
  }
  path = Path(cycle_dir) / "manifest.yaml"
  writeAtomic(path, yaml.safe_dump(manifest, sort_keys=False))
  return path


def recordSubmodules(cycle_dir, machine, source):
  """! @brief Write the submodule commits of a machine's clone beside the manifest.
  @param cycle_dir directory of the cycle
  @param machine machine name
  @param source source directory
  """
  path = Path(cycle_dir) / f"submodules.{machine}.yaml"
  writeAtomic(path, yaml.safe_dump(submoduleCommits(source), sort_keys=False))
