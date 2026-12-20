# Beyond Local Statistics: Can Collective Network Signatures Reveal Underlying Geometry?

Source of the interactive article, its Methods, Supplementary and Reproducibility pages, and the PDF.

- **Authors**: Aaryan Singh (Jaypee University of Information Technology, Solan, India) and Arvind Iyer
  (Princess Margaret Cancer Centre, University Health Network, Toronto, Canada; corresponding author)
- **Version**: 1.0.0, 20 December 2026
- **DOI**: [10.5281/zenodo.25464303](https://doi.org/10.5281/zenodo.25464303) (article, code and results)
- **Website**: <https://curiogen.github.io/Beyond-Local-Statistics/>
- **Code and numerical results**:
  [Signatures-Induced-by-Network-Geometry](https://github.com/curiogen/Signatures-Induced-by-Network-Geometry)

## Rendering

```bash
quarto render            # website in _site/ and the PDF as _site/index.pdf
quarto preview           # live preview
```

Requires [Quarto](https://quarto.org) 1.10 or later; the PDF uses Quarto's built-in Typst engine. Rendering reads
the saved results in this repository and recomputes nothing. Quarto prints `WARN: OJS block count mismatch` for the
article; the warning concerns error-message line numbers only.

## Contents

| Path | Contents |
|---|---|
| `index.qmd` | the article (HTML and PDF) |
| `methods.qmd`, `supplementary.qmd`, `reproducibility.qmd`, `about.qmd` | further pages |
| `_includes/`, `js/netmodels.js` | interactive illustrations (Observable JS) and the models they simulate |
| `figures/`, `data/`, `_generated/`, `_variables.yml` | figures, data, tables and quoted numbers, copied from the research repository by `build_web_data.py` |
| `_authors.yml` | author, affiliation and publication metadata (single source) |
| `tools/sync_metadata.py` | writes `_generated/` author sections, back matter, citation, `CITATION.cff` and `.zenodo.json` |
| `_typst/` | PDF title block, page style and the filter that turns links between pages into website links |
| `references.bib`, `styles.scss`, `assets/` | bibliography, design and logo |

After editing `_authors.yml`, run `python tools/sync_metadata.py ../Signatures-Induced-by-Network-Geometry`. After
a new analysis run, run `python build_web_data.py ../Signatures-Induced-by-Network-Geometry`.

## Deployment

`.github/workflows/publish.yml` renders the site and deploys it to GitHub Pages on every push to `main`, once the
repository is public and Settings → Pages → Source is set to "GitHub Actions".

## Licence

Article text and figures: CC BY 4.0 ([`LICENSE-CC-BY-4.0.txt`](LICENSE-CC-BY-4.0.txt)). Code: MIT
([`LICENSE`](LICENSE)). Details: [`LICENSES.md`](LICENSES.md).
