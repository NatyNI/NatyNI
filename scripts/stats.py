"""Generate GitHub stats + top-languages SVG cards (light and dark) into dist/.

Runs inside GitHub Actions with the built-in GITHUB_TOKEN. Standard library only.
"""
import json
import os
import sys
import urllib.request
from html import escape

USER = os.environ.get("GH_USER", "NatyNI")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = sys.argv[1] if len(sys.argv) > 1 else "dist"

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    repositories(ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, first: 100) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar { totalContributions }
    }
  }
}
"""

THEMES = {
    "light": {"bg": "#ffffff", "border": "#d0d7de", "title": "#0e7490", "text": "#24292f", "muted": "#57606a", "icon": "#0e7490", "track": "#eaeef2"},
    "dark": {"bg": "#0d1117", "border": "#30363d", "title": "#2dd4bf", "text": "#e6edf3", "muted": "#8b949e", "icon": "#2dd4bf", "track": "#21262d"},
}

ICONS = {
    "star": "M8 .25a.75.75 0 0 1 .673.418l1.882 3.815 4.21.612a.75.75 0 0 1 .416 1.279l-3.046 2.97.719 4.192a.751.751 0 0 1-1.088.791L8 12.347l-3.766 1.98a.75.75 0 0 1-1.088-.79l.72-4.194L.818 6.374a.75.75 0 0 1 .416-1.28l4.21-.611L7.327.668A.75.75 0 0 1 8 .25Z",
    "commit": "M11.93 8.5a4.002 4.002 0 0 1-7.86 0H.75a.75.75 0 0 1 0-1.5h3.32a4.002 4.002 0 0 1 7.86 0h3.32a.75.75 0 0 1 0 1.5Zm-1.43-.75a2.5 2.5 0 1 0-5 0 2.5 2.5 0 0 0 5 0Z",
    "pr": "M1.5 3.25a2.25 2.25 0 1 1 3 2.122v5.256a2.251 2.251 0 1 1-1.5 0V5.372A2.25 2.25 0 0 1 1.5 3.25Zm5.677-.177L9.573.677A.25.25 0 0 1 10 .854V2.5h1A2.5 2.5 0 0 1 13.5 5v5.628a2.251 2.251 0 1 1-1.5 0V5a1 1 0 0 0-1-1h-1v1.646a.25.25 0 0 1-.427.177L7.177 3.427a.25.25 0 0 1 0-.354Z",
    "contrib": "M1.5 1.75V13.5h13.75a.75.75 0 0 1 0 1.5H.75a.75.75 0 0 1-.75-.75V1.75a.75.75 0 0 1 1.5 0Zm14.28 2.53-5.25 5.25a.75.75 0 0 1-1.06 0L7 7.06 4.28 9.78a.751.751 0 0 1-1.042-.018.751.751 0 0 1-.018-1.042l3.25-3.25a.75.75 0 0 1 1.06 0L10 7.94l4.72-4.72a.751.751 0 0 1 1.042.018.751.751 0 0 1 .018 1.042Z",
    "repo": "M2 2.5A2.5 2.5 0 0 1 4.5 0h8.75a.75.75 0 0 1 .75.75v12.5a.75.75 0 0 1-.75.75h-2.5a.75.75 0 0 1 0-1.5h1.75v-2h-8a1 1 0 0 0-.714 1.7.75.75 0 1 1-1.072 1.05A2.495 2.495 0 0 1 2 11.5Zm10.5-1h-8a1 1 0 0 0-1 1v6.708A2.486 2.486 0 0 1 4.5 9h8ZM5 12.25a.25.25 0 0 1 .25-.25h3.5a.25.25 0 0 1 .25.25v3.25a.25.25 0 0 1-.4.2l-1.45-1.087a.249.249 0 0 0-.3 0L5.4 15.7a.25.25 0 0 1-.4-.2Z",
    "people": "M2 5.5a3.5 3.5 0 1 1 5.898 2.549 5.508 5.508 0 0 1 3.034 4.084.75.75 0 1 1-1.482.235 4 4 0 0 0-7.9 0 .75.75 0 0 1-1.482-.236A5.507 5.507 0 0 1 3.102 8.05 3.493 3.493 0 0 1 2 5.5ZM11 4a3.001 3.001 0 0 1 2.22 5.018 5.01 5.01 0 0 1 2.56 3.012.749.749 0 0 1-.885.954.752.752 0 0 1-.549-.514 3.507 3.507 0 0 0-2.522-2.372.75.75 0 0 1-.574-.73v-.352a.75.75 0 0 1 .416-.672A1.5 1.5 0 0 0 11 5.5.75.75 0 0 1 11 4Zm-5.5-.5a2 2 0 1 0-.001 3.999A2 2 0 0 0 5.5 3.5Z",
}

FONT = "'Segoe UI',-apple-system,BlinkMacSystemFont,Helvetica,Arial,sans-serif"


def fetch():
    body = json.dumps({"query": QUERY, "variables": {"login": USER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={"Authorization": f"bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "profile-stats"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]["user"]


def summarize(u):
    repos = u["repositories"]["nodes"]
    cc = u["contributionsCollection"]
    langs = {}
    for r in repos:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, {"size": 0, "color": e["node"]["color"] or "#8b949e"})
            langs[n]["size"] += e["size"]
    total = sum(v["size"] for v in langs.values()) or 1
    top = sorted(langs.items(), key=lambda kv: kv[1]["size"], reverse=True)[:6]
    return {
        "stars": sum(r["stargazerCount"] for r in repos),
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": u["pullRequests"]["totalCount"],
        "contribs": cc["contributionCalendar"]["totalContributions"],
        "repos": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "langs": [(n, v["color"], v["size"] * 100 / total) for n, v in top],
    }


def card(w, h, t, title, inner):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">
<style>
.ti{{font:600 17px {FONT};fill:{t['title']}}}
.lb{{font:400 14px {FONT};fill:{t['text']}}}
.vl{{font:700 14px {FONT};fill:{t['text']}}}
.sm{{font:400 12px {FONT};fill:{t['muted']}}}
.row{{animation:in .6s ease-out both}}
@keyframes in{{from{{opacity:0;transform:translateX(-6px)}}to{{opacity:1;transform:none}}}}
@media (prefers-reduced-motion:reduce){{.row{{animation:none}}}}
</style>
<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="8" fill="{t['bg']}" stroke="{t['border']}"/>
<text class="ti" x="24" y="36">{escape(title)}</text>
{inner}
</svg>
"""


def stats_card(s, t):
    rows = [
        ("star", "Total stars earned", s["stars"]),
        ("commit", "Commits (last year)", s["commits"]),
        ("pr", "Pull requests", s["prs"]),
        ("contrib", "Contributions (last year)", s["contribs"]),
        ("repo", "Public repositories", s["repos"]),
        ("people", "Followers", s["followers"]),
    ]
    out = []
    for i, (ic, label, val) in enumerate(rows):
        y = 70 + i * 28
        out.append(
            f'<g class="row" style="animation-delay:{i*120}ms" transform="translate(24,{y})">'
            f'<path d="{ICONS[ic]}" fill="{t["icon"]}" transform="translate(0,-12)"/>'
            f'<text class="lb" x="26" y="0">{label}</text>'
            f'<text class="vl" x="372" y="0" text-anchor="end">{val:,}</text></g>'
        )
    return card(420, 240, t, "Natanael's GitHub Stats", "\n".join(out))


def langs_card(s, t):
    x, bar = 24.0, []
    for _, color, pct in s["langs"]:
        w = 372 * pct / 100
        bar.append(f'<rect x="{x:.2f}" y="56" width="{w:.2f}" height="10" fill="{color}"/>')
        x += w
    items = []
    for i, (name, color, pct) in enumerate(s["langs"]):
        cx = 24 + (i % 2) * 190
        cy = 96 + (i // 2) * 30
        items.append(
            f'<g class="row" style="animation-delay:{i*100}ms"><circle cx="{cx+6}" cy="{cy-4}" r="6" fill="{color}"/>'
            f'<text class="lb" x="{cx+20}" y="{cy}">{escape(name)}</text>'
            f'<text class="sm" x="{cx+176}" y="{cy}" text-anchor="end">{pct:.1f}%</text></g>'
        )
    inner = (
        f'<clipPath id="c"><rect x="24" y="56" width="372" height="10" rx="5"/></clipPath>'
        f'<rect x="24" y="56" width="372" height="10" rx="5" fill="{t["track"]}"/>'
        f'<g clip-path="url(#c)">{"".join(bar)}</g>' + "\n".join(items)
    )
    return card(420, 240, t, "Most Used Languages", inner)


def main():
    s = summarize(fetch()) if TOKEN else json.load(open(os.environ["STATS_SAMPLE"]))
    os.makedirs(OUT, exist_ok=True)
    for name, t in THEMES.items():
        suffix = "" if name == "light" else "-dark"
        open(f"{OUT}/stats{suffix}.svg", "w").write(stats_card(s, t))
        open(f"{OUT}/langs{suffix}.svg", "w").write(langs_card(s, t))
    print(json.dumps({k: v for k, v in s.items() if k != "langs"}), [l[0] for l in s["langs"]])


if __name__ == "__main__":
    main()
