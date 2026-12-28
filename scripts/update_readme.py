"""Build the wood-themed profile README from public GitHub repositories."""
import html
import json
import os
import urllib.request
from datetime import datetime, timezone

USER = "abrarishere"
# Settings you can edit
HIDE = {USER}
SHOW_FORKS = {"codeboard"}
ORDER = ["pipsprout", "Cheslyze", "sky-start", "codeboard", "acodeAnimationPlugin", "dotfiles"]
TITLES = {"pipsprout": "PipSprout", "Cheslyze": "Cheslyze", "sky-start": "Sky Start",
          "codeboard": "CodeBoard", "acodeAnimationPlugin": "Motion Studio", "dotfiles": "Dotfiles"}
LABELS = {"pipsprout": "KIDS LEARNING APP", "Cheslyze": "CHESS ANALYSIS", "sky-start": "NEW TAB PAGE",
          "codeboard": "ANDROID KEYBOARD", "acodeAnimationPlugin": "ACODE PLUGIN", "dotfiles": "CONFIGURATION"}
START, END = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"

SERIF, MONO = "Georgia,serif", "Courier New,monospace"

QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes { name url isFork isArchived stargazerCount primaryLanguage { name } }
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
    }
  }
}
"""


def fetch():
    now = datetime.now(timezone.utc)
    variables = {"login": USER, "from": f"{now.year}-01-01T00:00:00Z", "to": now.isoformat()}
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "User-Agent": USER},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        result = json.load(response)
    if "errors" in result:
        raise RuntimeError(result["errors"])
    return result["data"]["user"]


def text(x, y, size, value, font=MONO, fill="#6b573b", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>'
            f'{html.escape(str(value))}</text>')


def board(width, height, body):
    """A parchment sheet pinned to a wooden board."""
    pins = "".join(f'<circle cx="{x}" cy="{y}" r="4" fill="#97774a"/>'
                   for x in (28, width - 28) for y in (28, height - 28))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n'
            '<pattern id="g" width="150" height="19" patternUnits="userSpaceOnUse">'
            '<path d="M0 6C40 0 80 15 150 6" fill="none" stroke="#b88b5a" stroke-opacity=".2" stroke-width="2"/></pattern>\n'
            f'<rect width="{width}" height="{height}" rx="8" fill="#3d2a1b"/>'
            f'<rect width="{width}" height="{height}" rx="8" fill="url(#g)"/>\n'
            f'<rect x="14" y="14" width="{width - 28}" height="{height - 28}" rx="4" fill="#eadfc4" '
            f'stroke="#8b704b" stroke-width="3"/>{pins}\n{body}\n</svg>\n')


def rule(x1, x2, y, colour="#9c835e", size=1.5):
    return f'<path d="M{x1} {y}H{x2}" stroke="{colour}" stroke-width="{size}"/>'


def header(width, height, name_size):
    mid = height // 2
    body = (text(48, 62, 16, "ABRAR'S WORKBENCH", extra='letter-spacing="3"') + rule(48, width - 48, 80)
            + text(46, mid + 38, name_size, USER, SERIF, "#30291f", 'font-weight="bold"')
            + rule(50, 340, mid + 62, "#68734d", 5)
            + text(50, height - 46, 22, "Apps for desktop, Android and the browser", SERIF, "#423626"))
    return board(width, height, body)


def card(number, title, label):
    size = min(36, int(560 / max(len(title), 1)))
    body = (text(36, 54, 15, f"{number:02d}", extra='letter-spacing="2"') + rule(36, 354, 68)
            + text(36, 128, size, title, SERIF, "#342b20", 'font-weight="bold"')
            + rule(36, 112, 148, "#68734d", 4)
            + text(36, 182, 15, label, extra='letter-spacing="1.5"'))
    return board(390, 220, body)


def stats_panel(width, columns, stats, year):
    rows = (len(stats) + columns - 1) // columns
    cell = (width - 72) // columns
    body = text(48, 62, 16, f"WORKBENCH RECORDS / {year}", extra='letter-spacing="3"') + rule(48, width - 48, 80)
    for i, (label, value) in enumerate(stats):
        x, y = 48 + (i % columns) * cell, 100 + (i // columns) * 108
        body += (f'<rect x="{x}" y="{y}" width="{cell - 24}" height="88" rx="3" fill="#e2d5b6" stroke="#9e8965" stroke-width="2"/>'
                 + text(x + 16, y + 28, 14, label, extra='letter-spacing="1.5"')
                 + text(x + 16, y + 70, 34, value, SERIF, "#342b20", 'font-weight="bold"'))
    return board(width, 130 + rows * 108, body)


def button(label):
    return board(390, 96, text(195, 57, 24, label, SERIF, "#342b20", 'font-weight="bold" text-anchor="middle"'))


def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(content)


def build(user, year):
    nodes = user["repositories"]["nodes"]
    shown = [r for r in nodes if r["name"] not in HIDE and not r["isArchived"]
             and (not r["isFork"] or r["name"] in SHOW_FORKS)]
    # repos named in ORDER come first; new ones follow, newest activity first
    shown.sort(key=lambda r: ORDER.index(r["name"]) if r["name"] in ORDER else len(ORDER))
    if not shown:
        raise SystemExit("No projects found, nothing changed")

    links, files = [], set()
    for number, repo in enumerate(shown, 1):
        name = repo["name"]
        title = TITLES.get(name, name)
        language = (repo.get("primaryLanguage") or {}).get("name", "PROJECT")
        path = f"assets/cards/{name}.svg"
        write(path, card(number, title, LABELS.get(name, language.upper())))
        files.add(f"{name}.svg")
        links.append(f'<a href="{repo["url"]}"><img src="{path}" width="390" alt="{html.escape(title)}"></a>')
    for old in os.listdir("assets/cards"):
        if old.endswith(".svg") and old not in files:
            os.remove(f"assets/cards/{old}")

    own = [r for r in nodes if not r["isFork"]]
    done = user["contributionsCollection"]
    stats = [("PUBLIC REPOS", len(own)), ("STARS", sum(r["stargazerCount"] for r in own)),
             ("FOLLOWERS", user["followers"]["totalCount"]), ("COMMITS", done["totalCommitContributions"]),
             ("PULL REQUESTS", done["totalPullRequestContributions"]), ("ISSUES", done["totalIssueContributions"])]
    write("assets/header.svg", header(820, 300, 88))
    write("assets/header-narrow.svg", header(480, 320, 62))
    write("assets/stats.svg", stats_panel(820, 3, stats, year))
    write("assets/stats-narrow.svg", stats_panel(480, 2, stats, year))
    write("assets/linkedin.svg", button("Find me on LinkedIn"))
    return "\n".join(links)


def main():
    with open("README.md", encoding="utf-8") as file:
        readme = file.read()
    if START not in readme or END not in readme:
        raise SystemExit("README.md is missing the PROJECTS markers")
    links = build(fetch(), datetime.now(timezone.utc).year)
    before, rest = readme.split(START, 1)
    after = rest.split(END, 1)[1]
    write("README.md", f"{before}{START}\n{links}\n{END}{after}")


if __name__ == "__main__":
    main()
