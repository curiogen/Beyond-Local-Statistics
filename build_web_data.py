"""Optional: update the article's data, tables and figures from a checkout of the
research repository (Signatures-Induced-by-Network-Geometry).

The website renders from the files already stored here and does not need this
script. Run it only after the analysis has been rerun:

    python build_web_data.py /path/to/Signatures-Induced-by-Network-Geometry

It copies, and recomputes nothing:
  data/*.csv          verified numerical outputs used by the interactive figures
  _generated/*.md     tables included in the pages
  figures/*.png       the assembled figures (2.0 Figures/panels/)
  _variables.yml      every number quoted in the text
                      (1.3 Validation/results/summary_numbers.yml)
"""
import json
import shutil
import sys
from pathlib import Path

import pandas as pd

if len(sys.argv) != 2:
    sys.exit(__doc__)
ROOT = Path(sys.argv[1]).expanduser().resolve()          # the research repository
if not (ROOT / "netgeom").is_dir():
    sys.exit(f"{ROOT} is not a checkout of the research repository (no netgeom/ folder)")
sys.path.insert(0, str(ROOT))
from netgeom.design import GENERATION_LOG, SPECTRA, VALIDATION, load_config, observables_path  # noqa: E402
from netgeom.observables import DEFINITIONS, LABELS  # noqa: E402

WEB = Path(__file__).resolve().parent                     # this repository
FIG = ROOT / "2.0 Figures"
CFG = load_config()
NAMES = {"citation": "arXiv HEP-PH citations", "email": "Enron e-mail", "twitch": "Twitch users (Germany)"}
SOURCES = {"citation": "SNAP `cit-HepPh` [@Leskovec2005]", "email": "SNAP `email-Enron` [@Klimt2004; @Leskovec2009]",
           "twitch": "SNAP `twitch/DE` [@Rozemberczki2021]"}


def md_table(df: pd.DataFrame, caption: str = "", label: str = "") -> str:
    head = "| " + " | ".join(df.columns) + " |\n|" + "|".join("---" for _ in df.columns) + "|\n"
    body = "".join("| " + " | ".join(str(v) for v in row) + " |\n" for row in df.itertuples(index=False))
    cap = f"\n: {caption}" + (f" {{#{label}}}" if label else "") + "\n" if caption else ""
    return head + body + cap


def f3(x):
    return f"{x:.3f}"


def main():
    (WEB / "data").mkdir(exist_ok=True)
    (WEB / "_generated").mkdir(exist_ok=True)
    (WEB / "figures").mkdir(exist_ok=True)

    # ---- data for interactive figures (copies of verified outputs)
    summary = pd.read_csv(SPECTRA / "summary.csv")
    for f in ("summary", "eigenvalues", "eigenvectors", "correlations"):
        shutil.copy(SPECTRA / f"{f}.csv", WEB / "data" / f"{f}.csv")
    shutil.copy(FIG / "source_data" / "convergence.csv", WEB / "data" / "convergence.csv")
    refs = ["hyperbolic_ref", "waxman_ref", "er_hyperbolic_ref", "dp_hyperbolic_ref"]
    pd.concat([pd.read_csv(observables_path(n)).iloc[: CFG["ensemble_size"]].assign(ensemble=n) for n in refs]
              ).to_csv(WEB / "data" / "reference_observables.csv", index=False, float_format="%.5g")
    labels = pd.DataFrame({"observable": list(LABELS), "label": list(LABELS.values()),
                           "definition": [DEFINITIONS[k] for k in LABELS]})
    labels.to_csv(WEB / "data" / "observables.csv", index=False)

    # ---- figures
    for png in (FIG / "panels").glob("*.png"):
        shutil.copy(png, WEB / "figures" / png.name)

    # ---- tables
    obs = pd.DataFrame({"Observable": [f"`{k}`" for k in DEFINITIONS], "Definition": list(DEFINITIONS.values())})
    (WEB / "_generated" / "observables.md").write_text(
        md_table(obs, "The 15 observables, computed on the largest connected component of every network.", "tbl-observables"))

    ov = pd.read_csv(VALIDATION / "subsample_overlap.csv").set_index("dataset")
    rows = [{"Network": NAMES[d], "Source": SOURCES[d], "Nodes": f"{int(ov.loc[d, 'network_nodes']):,}".replace(",", " "),
             "Edges": f"{int(ov.loc[d, 'network_edges']):,}".replace(",", " ")} for d in CFG["empirical"]["datasets"]]
    (WEB / "_generated" / "datasets.md").write_text(md_table(pd.DataFrame(rows),
        "Empirical networks after making edges undirected, removing self-loops and keeping the largest connected component.", "tbl-data"))

    ovt = ov.reset_index()
    ovt = pd.DataFrame({"Network": ovt.dataset.map(NAMES), "Subsamples": ovt.M, "Nodes each": ovt.subsample_nodes,
                        "Mean pairwise overlap (Jaccard)": ovt.jaccard_mean.map(f3), "Largest overlap": ovt.jaccard_max.map(f3),
                        "Share of network ever sampled": ovt.fraction_of_network_covered.map(lambda x: f"{100 * x:.0f} %")})
    (WEB / "_generated" / "overlap.md").write_text(md_table(ovt, "Overlap between the breadth-first subsamples of each network.", "tbl-overlap"))

    keep = summary
    t = pd.DataFrame({"Ensemble": "`" + keep.ensemble + "`", "M": keep.M, "p": keep.p,
                      "λ₁/p": keep.lambda1_share.map(f3),
                      "95 % BCa": "[" + keep.lambda1_share_ci_low.map(f3) + ", " + keep.lambda1_share_ci_high.map(f3) + "]",
                      "shuffled (95th pct.)": keep.null_lambda1_share_q95.map(f3),
                      "PR": keep.participation_ratio.map(lambda x: f"{x:.2f}"),
                      "modes for 80 %": keep.modes_for_80pct,
                      "in LCC": keep.lcc_fraction_mean.map(lambda x: f"{100 * x:.0f} %")})
    (WEB / "_generated" / "spectral_summary.md").write_text(md_table(t, "Spectral summary of every ensemble. PR: participation ratio; LCC: largest connected component (mean fraction of nodes).", "tbl-spectral-summary"))

    log = pd.read_csv(GENERATION_LOG)
    syn = log[log.model.isin(["hyperbolic", "waxman"])]
    g = pd.DataFrame({"Ensemble": "`" + syn.ensemble + "`", "N": syn.param_N.astype(int), "target k": syn.param_k.astype(int),
                      "T": syn.param_T.map(lambda x: "" if pd.isna(x) else f"{x:g}"),
                      "γ": syn.param_gamma.map(lambda x: "" if pd.isna(x) else f"{x:g}"),
                      "α": syn.param_alpha.map(lambda x: "" if pd.isna(x) else f"{x:g}"),
                      "R or q": [f"R = {r:.3f}" if not pd.isna(r) else f"q = {q:.3f}" for r, q in zip(syn.R, syn.q)],
                      "realized mean degree": [f"{a:.2f} ± {b:.2f}" for a, b in zip(syn.realized_mean_degree, syn.realized_mean_degree_sd)]})
    (WEB / "_generated" / "generators.md").write_text(md_table(g, "Synthetic configurations: calibrated connection scale and realized mean degree (mean ± s.d. over realizations).", "tbl-generators"))

    swaps = log[log.model == "dp"][["ensemble", "incomplete_swaps"]]
    (WEB / "_generated" / "swaps.txt").write_text(str(int(swaps.incomplete_swaps.sum())))

    red = pd.read_csv(VALIDATION / "redundancy_groups.csv")
    red = red[red.ensemble.isin(["hyperbolic_ref", "waxman_ref", "er_hyperbolic_ref", "dp_hyperbolic_ref",
                                 "empirical_citation", "empirical_email", "empirical_twitch"])]
    red = pd.DataFrame({"Ensemble": "`" + red.ensemble + "`",
                        "Observables with |r| > 0.9 (linked)": red.observables.str.replace("; ", ", ")})
    (WEB / "_generated" / "redundancy.md").write_text(md_table(red, "Groups of near-duplicate observables.", "tbl-redundancy"))

    stab = pd.read_csv(VALIDATION / "stability.csv")
    base = pd.read_csv(VALIDATION / "stability_baseline.csv")
    q05 = base.groupby("model").cos_v1.quantile(0.05)
    med = base.groupby("model").cos_v1.median()
    st = pd.DataFrame({"Model": stab.model, "Variation": stab.variation, "|cos| with reference": stab.cos_v1.map(f3),
                       "same-parameter median": stab.model.map(med).map(f3), "same-parameter 5th pct.": stab.model.map(q05).map(f3),
                       "outside baseline?": ["yes" if c < stab_q else "no" for c, stab_q in zip(stab.cos_v1, stab.model.map(q05))]})
    (WEB / "_generated" / "stability.md").write_text(md_table(st, "Leading-mode similarity between each parameter variation and its reference, compared with independent ensembles at identical parameters.", "tbl-stability"))

    shutil.copy(VALIDATION.parent / "summary_numbers.yml", WEB / "_variables.yml")

    json.dump({"observables": json.load(open(SPECTRA / "observable_set.json"))["observables"]},
              open(WEB / "data" / "observable_set.json", "w"))
    print("website data written")


if __name__ == "__main__":
    main()
