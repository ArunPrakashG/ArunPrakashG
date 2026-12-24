#!/usr/bin/env python3
"""Refresh assets/stats.svg from the GitHub API. Run from anywhere; uses GITHUB_TOKEN if set."""
import json
import os
import urllib.request
from collections import Counter
from datetime import date, datetime, timedelta
from pathlib import Path

SANS = "system-ui,-apple-system,'Segoe UI',Roboto,'Helvetica Neue',Arial,sans-serif"
LIME, PAPER, INK, SOFT = "#dcff3d", "#ece9e2", "#0b0b0c", "#a5a198"
USER = "ArunPrakashG"
OUT = Path(__file__).resolve().parent.parent / "assets" / "stats.svg"
LANG_COLORS = {
    "Dart": "#00b4ab", "Rust": "#dea584", "C#": "#38a169", "Python": "#3572a5", "TypeScript": "#3178c6",
    "JavaScript": "#f1e05a", "PHP": "#8892bf", "Go": "#00add8", "Kotlin": "#a97bff", "Swift": "#f05138",
    "Shell": "#89e051", "HTML": "#e34c26", "CSS": "#8b6bd6", "C++": "#f34b7d", "Java": "#b07219",
}


def get(path):
    req = urllib.request.Request(f"https://api.github.com{path}", headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-stats"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.load(resp)


def fetch():
    profile = get(f"/users/{USER}")
    repos, page = [], 1
    while True:
        batch = get(f"/users/{USER}/repos?type=owner&per_page=100&page={page}")
        repos += batch
        if len(batch) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    pushed = {r["name"]: datetime.fromisoformat(r["pushed_at"].replace("Z", "+00:00")) for r in own}
    last_push = max(pushed.values())
    cutoff = last_push - timedelta(days=730)  # languages reflect recent work, not old libraries
    langs = Counter(r["language"] for r in own if r["language"] and pushed[r["name"]] >= cutoff)
    return {
        "repos": len(own),
        "stars": sum(r["stargazers_count"] for r in own),
        "followers": profile["followers"],
        "last_push": last_push,
        "langs": langs.most_common(5),
    }


def tile(x, value, label):
    return (
        f'<text x="{x}" y="92" font-family="{SANS}" font-size="48" font-weight="800" fill="{PAPER}">{value}</text>'
        f'<text x="{x}" y="120" font-family="{SANS}" font-size="16" fill="{SOFT}">{label}</text>'
    )


def render(d):
    total = sum(n for _, n in d["langs"]) or 1
    bar, legend, x = [], [], 48.0
    for i, (lang, n) in enumerate(d["langs"]):
        w = 904 * n / total
        color = LANG_COLORS.get(lang, SOFT)
        bar.append(f'<rect x="{x:.1f}" y="184" width="{max(w - 4, 2):.1f}" height="12" rx="6" fill="{color}"/>')
        lx = 48 + i * 182
        legend.append(
            f'<circle cx="{lx + 6}" cy="225" r="6" fill="{color}"/>'
            f'<text x="{lx + 20}" y="230.5" font-family="{SANS}" font-size="16" fill="{PAPER}">{lang} <tspan fill="{SOFT}">{round(100 * n / total)}%</tspan></text>'
        )
        x += w
    tiles = "".join(
        [
            tile(48, d["repos"], "public repos"),
            tile(276, d["stars"], "stars"),
            tile(504, d["followers"], "followers"),
            tile(732, d["last_push"].strftime("%-d %b"), "last public push"),
        ]
    )
    label = f"{d['repos']} public repos, {d['stars']} stars, {d['followers']} followers. Main languages of the last two years: " + ", ".join(k for k, _ in d["langs"])
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 264" width="1000" height="264" role="img" aria-label="{label}">
<rect width="1000" height="264" rx="18" fill="{INK}"/>
{tiles}
<text x="48" y="166" font-family="{SANS}" font-size="16" fill="{SOFT}">Main languages of my public repos, last two years</text>
{''.join(bar)}
{''.join(legend)}
</svg>
"""


if __name__ == "__main__":
    OUT.write_text(render(fetch()), encoding="utf-8")
    print("wrote", OUT)
