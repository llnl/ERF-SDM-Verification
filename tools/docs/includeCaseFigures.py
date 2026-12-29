"""! @file includeCaseFigures.py
@brief Add a Figures section to every case page whose figure blocks exist in docs/cases/figures/.

The section includes figures/{case}.md, the file that sdmverify figures writes, and goes before the
section "Members and cost" (or at the end). Pages that have it already are left as they are.
Usage: python3 tools/docs/includeCaseFigures.py
"""

from pathlib import Path

## Directory of the case pages.
PAGES = Path(__file__).resolve().parents[2] / "docs" / "cases"

## Section that the Figures section goes before.
BEFORE = "## Members and cost"


def includeFigures(page):
  """! @brief Add the Figures section to one case page.
  @param page path of the page
  @return True when the page changed
  """
  blocks = PAGES / "figures" / f"{page.stem}.md"
  text = page.read_text()
  if not blocks.is_file() or "## Figures" in text:
    return False
  section = f"## Figures\n\n```{{include}} figures/{page.stem}.md\n```\n\n"
  text = text.replace(BEFORE, section + BEFORE, 1) if BEFORE in text else text.rstrip("\n") + "\n\n" + section
  page.write_text(text.rstrip("\n") + "\n")
  return True


def main():
  """! @brief Update every case page."""
  for page in sorted(PAGES.glob("*.md")):
    if page.name != "README.md" and includeFigures(page):
      print(f"{page.name}: Figures section added")


if __name__ == "__main__":
  main()
