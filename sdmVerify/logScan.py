"""! @file logScan.py
@brief Reading ERF screen output: completion, NaN and abort markers, profiler times, memory.

The patterns match the AMReX and ERF output of the commits tested so far. A run is complete
when AMReX reports that it finalized. TinyProfiler tables give the time of each region, per launch of
the program: a log of several segments or sweep points holds one table for each launch that finalized.
The tables of profiled code regions (BEGIN REGION ... END REGION) that follow the main table are skipped.
"""

import re
from dataclasses import dataclass, field
from pathlib import Path

## Line that AMReX prints when it finalizes; its presence marks a complete run.
COMPLETION_PATTERN = re.compile(r"AMReX \(.*\) finalized")
## Line that AMReX prints when it starts; it opens each launch of a joined log.
START_PATTERN = re.compile(r"AMReX \(.*\) initialized")

## Markers of a NaN, a floating-point exception, an abort or a GPU memory fault (ROCm prints it as a warning).
FAILURE_PATTERNS = (
  re.compile(r"\bnan\b", re.IGNORECASE),
  re.compile(r"Erroneous arithmetic operation"),
  re.compile(r"amrex::Abort"),
  re.compile(r"HSA_STATUS_ERROR"),
  re.compile(r"^\s*Abort", re.MULTILINE),
  re.compile(r"Segfault|Segmentation fault|SIGSEGV"),
  re.compile(r"out of memory|OUT_OF_MEMORY|Out of Memory", re.IGNORECASE),
)

## Line of the ERF commit, written at start-up.
GIT_HASH_PATTERN = re.compile(r"ERF git hash:\s*(\S+)")

## Row of a TinyProfiler table: region name, call count, then exclusive or inclusive times.
PROFILER_ROW = re.compile(
  r"^(?P<name>\S.*?)\s+(?P<calls>\d+)\s+(?P<min>[\d.eE+-]+)\s+(?P<avg>[\d.eE+-]+)\s+"
  r"(?P<max>[\d.eE+-]+)\s+(?P<percent>[\d.]+)\s*%\s*$"
)

## Line that ERF prints at the end of each coarse step.
STEP_END_PATTERN = re.compile(r"Coarse STEP (\d+) ends")
## Profiler region of the whole time loop.
EVOLVE_REGION = "ERF::Evolve()"
## AMReX arena report of the largest memory in use, in megabytes.
MEMORY_PATTERN = re.compile(r"\[The\s+(\w+)\s+Arena\] space \(MB\) used spread across MPI: \[([^\]]*)\]")


@dataclass
class ProfiledLaunch:
  """! @brief One launch of the program that printed a TinyProfiler table.
  @arg steps coarse steps that ended in the launch
  @arg region_times maximum over ranks of the exclusive time of each profiler region, seconds
  """

  steps: int = 0
  region_times: dict = field(default_factory=dict)


@dataclass
class LogSummary:
  """! @brief What the screen output of one run shows.
  @arg path log file
  @arg complete whether AMReX finalized
  @arg failures failure markers found, with their line numbers
  @arg erf_version ERF git hash printed at start-up, or ""
  @arg launches launches that printed a profiler table, in log order (ProfiledLaunch)
  @arg memory_mb largest arena use over ranks, per arena, megabytes
  @arg last_step last coarse step that ended, 0 when none did
  @arg evolve_seconds maximum over ranks of the inclusive time of the time loop (EVOLVE_REGION), seconds
  """

  path: Path
  complete: bool = False
  failures: list = field(default_factory=list)
  erf_version: str = ""
  launches: list = field(default_factory=list)
  memory_mb: dict = field(default_factory=dict)
  last_step: int = 0
  evolve_seconds: float = 0.0

  @property
  def clean(self):
    """! @brief Complete and free of failure markers.
    @return True for a clean run
    """
    return self.complete and not self.failures


def scanLog(path, max_failures=20):
  """! @brief Summarize the screen output of a run.
  @param path log file
  @param max_failures failure lines kept
  @return LogSummary
  """
  summary = LogSummary(Path(path))
  if not summary.path.is_file():
    summary.failures.append("log file missing")
    return summary
  in_exclusive_table = in_inclusive_table = in_region = False
  steps = 0
  with summary.path.open(errors="replace") as handle:
    for number, line in enumerate(handle, start=1):
      if COMPLETION_PATTERN.search(line):
        summary.complete = True
      if START_PATTERN.search(line):
        steps, in_region = 0, False
      if len(summary.failures) < max_failures and any(p.search(line) for p in FAILURE_PATTERNS):
        summary.failures.append(f"{number}: {line.strip()[:200]}")
      match = GIT_HASH_PATTERN.search(line)
      if match:
        summary.erf_version = match.group(1)
      match = STEP_END_PATTERN.search(line)
      if match:
        summary.last_step = int(match.group(1))
        steps += 1
      if line.startswith(("BEGIN REGION", "END REGION")):
        in_region = line.startswith("BEGIN")
        in_exclusive_table = in_inclusive_table = False
        continue
      if in_region:
        continue
      if "Excl. Min" in line:
        summary.launches.append(ProfiledLaunch(steps))
        steps = 0
        in_exclusive_table, in_inclusive_table = True, False
        continue
      if "Incl. Min" in line:
        in_exclusive_table, in_inclusive_table = False, True
        continue
      if in_exclusive_table or in_inclusive_table:
        row = PROFILER_ROW.match(line.strip())
        if row and in_exclusive_table:
          summary.launches[-1].region_times[row.group("name")] = float(row.group("max"))
        elif row and row.group("name") == EVOLVE_REGION and not summary.evolve_seconds:
          summary.evolve_seconds = float(row.group("max"))
      match = MEMORY_PATTERN.search(line)
      if match:
        values = [float(v) for v in match.group(2).replace(",", " ").split()[:3] if v]
        if values:
          summary.memory_mb[match.group(1)] = max(values)
  return summary
