"""Write every derived copy of the author and publication metadata from _authors.yml.

    python tools/sync_metadata.py [path/to/Signatures-Induced-by-Network-Geometry]

Writes, in this repository:
  _generated/authors.md       author list with affiliations, links and correspondence (About page)
  _generated/back_matter.md   correspondence, disclaimer, contributions, funding, AI assistance,
                              acknowledgements, data and code availability (article, HTML and PDF)
  _generated/cite.md          how to cite, with a BibTeX entry (About page)
  _generated/title_note.md    correspondence and CurioGen line under the article title (HTML)
  CITATION.cff, .zenodo.json  citation and archive metadata (drafts until the authors approve)
and, if the research repository is given, its CITATION.cff and .zenodo.json.
"""
import json
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
META = yaml.safe_load((HERE / "_authors.yml").read_text())
PUB = META["publication"]
AFF = {a["id"]: a for a in META["affiliations"]}
TITLE = "Beyond Local Statistics: Can Collective Network Signatures Reveal Underlying Geometry?"
DRAFT = "Draft metadata for a working version; licence, funding and DOI await the authors' final approval."


def full(a):
    return f"{a['name']['given']} {a['name']['family']}"


def aff_text(ref):
    a = AFF[ref]
    return ", ".join([a["name"], a["city"], a["region"], a["country"]])


def credit(role):
    return role[0].upper() + role[1:]


def authors_md():
    out = []
    for a in META["author"]:
        name = full(a)
        lines = [f"**{name}**" + (" (corresponding author)" if a.get("corresponding") else "")]
        pos = PUB.get("positions", {}).get(name)
        lines += [f"{pos}, {aff_text(r['ref'])}" if pos else aff_text(r["ref"]) for r in a["affiliations"]]
        links = [f"[{a['email']}](mailto:{a['email']})", f"[Website]({a['url']})"]
        if a.get("orcid"):
            links.append(f"[ORCID {a['orcid']}](https://orcid.org/{a['orcid']})")
        lines.append(" · ".join(links))
        out.append("  \n".join(lines))
    return "\n\n".join(out) + "\n\n" + PUB["mentorship"] + "\n\n" + f"*Version {PUB['version']}, {PUB['status']}.* {PUB['status-note']}\n"


def back_matter_md():
    corr = next(a for a in META["author"] if a.get("corresponding"))
    contrib = " ".join(f"**{full(a)}:** " + ", ".join(credit(r) if i == 0 else r for i, r in enumerate(a["roles"])) + "."
                       for a in META["author"])
    sections = [
        ("Author information", "\n\n".join(
            [f"{full(a)}: {'; '.join(aff_text(r['ref']) for r in a['affiliations'])}." for a in META["author"]]
            + [f"Correspondence: {full(corr)} ([{corr['email']}](mailto:{corr['email']}))."])),
        ("Institutional disclaimer", PUB["disclaimer"]),
        ("Author contributions", f"CRediT taxonomy. {contrib}"),
        ("Funding", PUB["funding"]),
        ("Use of AI-assisted tools", PUB["ai-assistance"]),
        ("Acknowledgements", PUB["acknowledgements"]),
        ("Data availability", PUB["data-availability"]),
        ("Code availability", PUB["code-availability"]),
    ]
    # a statement left empty in _authors.yml (e.g. funding awaiting approval) is omitted, not shown as a placeholder
    return "\n\n".join(f"## {h} {{.appendix}}\n\n{t.strip()}" for h, t in sections if t) + "\n"


def title_note_md():
    corr = next(a for a in META["author"] if a.get("corresponding"))
    return (f"{PUB['status-note']}\n\n"
            f"A {PUB['identity']} research mentorship project · Correspondence: {full(corr)} "
            f"([{corr['email']}](mailto:{corr['email']})) · Affiliations are for identification only; "
            f"see the [institutional disclaimer](#institutional-disclaimer).\n")


def cite_md():
    names = " and ".join(f"{a['name']['family']}, {a['name']['given']}" for a in META["author"])
    key = f"{META['author'][0]['name']['family']}{PUB['year']}NetworkGeometry"
    return (f"```bibtex\n@misc{{{key},\n  author = {{{names}}},\n  title  = {{{TITLE}}},\n"
            f"  year   = {{{PUB['year']}}},\n  note   = {{Version {PUB['version']}, {PUB['status'].lower()}. {PUB['identity']} research mentorship initiative}},\n"
            f"  url    = {{{PUB['repository']}}}\n}}\n```\n")


def citation_cff():
    lines = [f"# {DRAFT}", "# Generated from _authors.yml (Beyond-Local-Statistics) by tools/sync_metadata.py.",
             "cff-version: 1.2.0", 'message: "If you use this work, please cite it as below."', "type: software",
             f'title: "{TITLE}"', f"version: {PUB['version']}", "authors:"]
    for a in META["author"]:
        lines += [f"  - family-names: {a['name']['family']}", f"    given-names: {a['name']['given']}",
                  f'    affiliation: "{"; ".join(aff_text(r["ref"]) for r in a["affiliations"])}"',
                  f"    email: {a['email']}", f'    website: "{a["url"]}"']
        if a.get("orcid"):
            lines.append(f'    orcid: "https://orcid.org/{a["orcid"]}"')
    lines += [f'repository-code: "{PUB["repository"]}"', "abstract: >-",
              "  Code, results and article for a study of correlation spectra of structural observables across",
              "  ensembles of hyperbolic, Euclidean (Waxman), randomized and empirical networks, conducted",
              f"  independently through the {PUB['identity']} research mentorship initiative.", "keywords:"]
    lines += [f"  - {k}" for k in PUB["keywords"]]
    lines += ["# license: to be decided before release", "# doi: added after the Zenodo deposit"]
    return "\n".join(lines) + "\n"


def zenodo_json():
    creators = []
    for a in META["author"]:
        c = {"name": f"{a['name']['family']}, {a['name']['given']}",
             "affiliation": "; ".join(aff_text(r["ref"]) for r in a["affiliations"])}
        if a.get("orcid"):
            c["orcid"] = a["orcid"]
        creators.append(c)
    return json.dumps({
        "title": TITLE, "version": PUB["version"], "upload_type": "software",
        "description": ("Code, numerical results, figures and article for a study of correlation spectra of structural "
                        "observables across ensembles of hyperbolic, Euclidean (Waxman), randomized and empirical networks. "
                        + " ".join(PUB["disclaimer"].split())),
        "creators": creators, "keywords": PUB["keywords"],
        "notes": " ".join(PUB["mentorship"].split()),
        "related_identifiers": [{"identifier": PUB["repository"], "relation": "isSupplementTo", "scheme": "url"}],
    }, indent=2, ensure_ascii=False) + "\n"


def main():
    gen = HERE / "_generated"
    gen.mkdir(exist_ok=True)
    (gen / "authors.md").write_text(authors_md())
    (gen / "back_matter.md").write_text(back_matter_md())
    (gen / "cite.md").write_text(cite_md())
    (gen / "title_note.md").write_text(title_note_md())
    targets = [HERE] + ([Path(sys.argv[1]).expanduser().resolve()] if len(sys.argv) > 1 else [])
    for t in targets:
        (t / "CITATION.cff").write_text(citation_cff())
        (t / ".zenodo.json").write_text(zenodo_json())
        print(f"CITATION.cff, .zenodo.json -> {t.name}")
    print("_generated/authors.md, back_matter.md, cite.md, title_note.md written")


if __name__ == "__main__":
    main()
