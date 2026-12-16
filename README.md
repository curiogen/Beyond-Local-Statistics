# Beyond Local Statistics: Can Collective Network Signatures Reveal Underlying Geometry?

Interactive article, methods, supplementary material and PDF for a study of correlation spectra of structural
observables across ensembles of hyperbolic, Euclidean (Waxman), randomized and real networks.

- **Authors**: Aaryan Singh (Jaypee University of Information Technology, Solan, India) and Arvind Iyer
  (Princess Margaret Cancer Centre, University Health Network, Toronto, Canada; corresponding author). Conducted
  independently through the CurioGen research mentorship initiative; affiliations are for identification only.
- **Version**: 0.9, Working Draft (not yet approved by all authors)
- **Code and numerical results**: the research repository Signatures-Induced-by-Network-Geometry

## Rendering

The site renders from the files stored in this repository alone; no analysis is rerun.

```bash
quarto render            # website in _site/, and the article as _site/index.pdf
quarto preview           # live preview while editing
```

Requires [Quarto](https://quarto.org) ≥ 1.6 (the PDF uses Quarto's built-in Typst engine; no LaTeX needed).
Rendered with Quarto 1.10.

Quarto prints `WARN: OJS block count mismatch` while rendering the article. It refers only to the line numbers that
Quarto would show in an error message for an interactive cell; the interactive figures are not affected.

## Contents

| Path | Contents |
|---|---|
| `index.qmd` | the article (HTML and PDF) |
| `methods.qmd`, `supplementary.qmd`, `reproducibility.qmd`, `about.qmd` | further pages |
| `_includes/` | interactive illustrations (Observable JS) included in the article |
| `js/netmodels.js` | network models used by the interactive illustrations (same equations as the analysis code) |
| `figures/` | the assembled figures, copied from the research repository (`2.0 Figures/panels/`) |
| `data/` | numerical results read by the interactive figures (copies of verified outputs) |
| `_generated/` | tables included in the pages |
| `_variables.yml` | every number quoted in the text, inserted as `{{< var name >}}` |
| `references.bib` | bibliography |
| `styles.scss`, `assets/` | design and logo |
| `_authors.yml` | the single source of author, affiliation and publication metadata |
| `_typst/` | the PDF title block (Quarto's Typst partials, adapted to show affiliations, links and correspondence) |
| `tools/sync_metadata.py` | writes the author sections, back matter, citation block, `CITATION.cff` and `.zenodo.json` from `_authors.yml` |

## Author and publication metadata

All author information, affiliations, contributions and the statements at the end of the article (disclaimer,
funding, AI assistance, data and code availability) are kept in `_authors.yml`. After editing it, run

```bash
python tools/sync_metadata.py ../Signatures-Induced-by-Network-Geometry   # path to the research repository is optional
```

which updates the generated sections here and `CITATION.cff` and `.zenodo.json` in both repositories.

## Updating from a new analysis run

`figures/`, `data/`, `_generated/` and `_variables.yml` are produced by the research repository. After the analysis
has been rerun there, copy the new outputs with

```bash
python build_web_data.py /path/to/Signatures-Induced-by-Network-Geometry
```

(Python with pandas and PyYAML, and the research repository's `netgeom` package, which the script imports from the
given path). The script recomputes nothing. Check `git diff` afterwards: if the analysis reproduced exactly, only
file timestamps change.

## Deployment

`.github/workflows/publish.yml` renders the site (HTML and PDF) and deploys it to GitHub Pages at
<https://curiogen.github.io/Beyond-Local-Statistics/> on every push to `main`. The workflow does nothing while
the repository is private; it publishes once the repository is public and Settings → Pages → Source is set to
"GitHub Actions".
