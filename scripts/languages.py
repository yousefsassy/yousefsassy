"""Draw a language bar (light + dark SVG) from public, non-fork repositories. Stdlib only."""
import json
import os
import urllib.request
from pathlib import Path

USER = "yousefsassy"
# Not representative of my own code: coursework scratch repos and a repo authored by someone else.
SKIP = {USER, "ooredoo_internship", "pharmacy", "github-test", "github-test2", "test"}
SHADES = {"light": ["#0F766E", "#334155", "#14B8A6", "#64748B", "#5EEAD4", "#CBD5E1"],
          "dark": ["#2DD4BF", "#E2E8F0", "#0D9488", "#94A3B8", "#99F6E4", "#475569"]}
TEXT = {"light": "#475569", "dark": "#94A3B8"}


def api(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "language-bar"}
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = f"Bearer {os.environ['GITHUB_TOKEN']}"
    with urllib.request.urlopen(urllib.request.Request(f"https://api.github.com{path}", headers=headers), timeout=30) as r:
        return json.load(r)


def shares(totals, keep=5):
    """Largest `keep` languages plus 'Other', as (name, fraction)."""
    ranked = sorted(totals.items(), key=lambda kv: -kv[1])
    rows, rest = ranked[:keep], sum(v for _, v in ranked[keep:])
    if rest:
        rows.append(("Other", rest))
    total = sum(v for _, v in rows) or 1
    return [(name, value / total) for name, value in rows]


def render(rows, mode, width=860):
    parts, x = [], 0.0
    for i, (_, share) in enumerate(rows):
        parts.append(f'<rect x="{x:.2f}" y="30" width="{max(share * width - 2, 1):.2f}" height="10" rx="3" fill="{SHADES[mode][i]}"/>')
        x += share * width
    font = "font-family=\"-apple-system,'Segoe UI',Helvetica,Arial,sans-serif\""
    parts.append(f'<text x="0" y="17" {font} font-size="14" font-weight="600" fill="{TEXT[mode]}">Languages in my public repositories (team projects included)</text>')
    for i, (name, share) in enumerate(rows):
        cx = i * width / len(rows)
        parts.append(f'<circle cx="{cx + 5:.1f}" cy="62" r="5" fill="{SHADES[mode][i]}"/>'
                     f'<text x="{cx + 16:.1f}" y="67" {font} font-size="13" fill="{TEXT[mode]}">{name} {share:.0%}</text>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="78" viewBox="0 0 {width} 78">{"".join(parts)}</svg>\n'


def main():
    totals = {}
    for repo in api(f"/users/{USER}/repos?per_page=100&type=owner"):
        if repo["fork"] or repo["name"] in SKIP:
            continue
        for name, size in api(f"/repos/{USER}/{repo['name']}/languages").items():
            totals[name] = totals.get(name, 0) + size
    rows = shares(totals)
    assert rows, "no language data returned"
    out = Path(__file__).resolve().parent.parent / "assets"
    for mode in SHADES:
        (out / f"languages-{mode}.svg").write_text(render(rows, mode), encoding="utf-8")
    print(", ".join(f"{n} {s:.0%}" for n, s in rows))


if __name__ == "__main__":
    assert [n for n, _ in shares({"a": 3, "b": 1}, keep=1)] == ["a", "Other"]
    main()
