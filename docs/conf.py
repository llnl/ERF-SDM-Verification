"""! @file conf.py
@brief Sphinx configuration of the guide and the results pages.
"""

## Project name shown in the page titles.
project = "ERF-SDM-Verification"

## Sphinx extensions: Markdown pages (MyST).
extensions = ["myst_parser"]

## MyST extensions: dollar math, amsmath environments, HTML in Markdown.
myst_enable_extensions = ["dollarmath", "amsmath", "html_image"]

## Source suffixes.
source_suffix = {".md": "markdown"}

## Files that are not pages.
exclude_patterns = [
  "_build",
  "README.md",
  "**/README.md",
  "cases/figures/*.md",
  "results/summary.md",
  "cases/sdmRegression/summary.md",
  "cases/sdmRegression/toc.md",
]

## Theme.
html_theme = "sphinx_rtd_theme"

## Static files: style sheet, status script.
html_static_path = ["_static"]

## status.json of the latest report, copied to the root of the site for the status script.
html_extra_path = ["results/status.json"]

## Style sheets added to every page.
html_css_files = ["custom.css"]

## Scripts added to every page.
html_js_files = ["status.js"]

## Complete navigation column on every page.
html_theme_options = {"collapse_navigation": False, "navigation_depth": 5}
