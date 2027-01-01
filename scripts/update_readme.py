"""Build the synthwave profile README from public GitHub data."""
import html
import json
import os
import textwrap
import urllib.request
from datetime import datetime, timedelta, timezone

USER = "abrarishere"
HIDE = {USER}
SHOW_FORKS = {"codeboard"}
ORDER = ["pipsprout", "Cheslyze", "sky-start", "codeboard", "acodeAnimationPlugin", "dotfiles", "keyshift"]
TITLES = {"pipsprout": "PipSprout", "Cheslyze": "Cheslyze", "sky-start": "Sky Start",
          "codeboard": "CodeBoard", "acodeAnimationPlugin": "Motion Studio", "dotfiles": "Dotfiles",
          "keyshift": "Keyshift"}
START, END = "<!-- PROJECTS:START -->", "<!-- PROJECTS:END -->"

SERIF, SANS = "Georgia,serif", "Arial,Helvetica,sans-serif"
TAGLINE = "I usually build the stuff I need"
PINK = "#ff45d4"
CYAN = "#34eaff"
PURPLE = "#a579ff"
GOLD = "#ffe66d"
WHITE = "#f5f0ff"
MUTED = "#b8add9"
MINT = "#8de0b5"
LEVEL_COLOURS = {
    "NONE": "#211844",
    "FIRST_QUARTILE": "#4b2478",
    "SECOND_QUARTILE": "#7b2ca1",
    "THIRD_QUARTILE": "#c637bd",
    "FOURTH_QUARTILE": CYAN,
}

QUERY = """
query($login: String!, $from: DateTime!, $calendarFrom: DateTime!, $to: DateTime!, $after: String) {
  user(login: $login) {
    followers { totalCount }
    repositories(first: 100, after: $after, ownerAffiliations: OWNER, privacy: PUBLIC,
                 orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes {
        name url description isFork isArchived stargazerCount
      }
      pageInfo { hasNextPage endCursor }
    }
    contributionsCollection(from: $from, to: $to) {
      totalCommitContributions totalPullRequestContributions totalIssueContributions
    }
    rollingContributions: contributionsCollection(from: $calendarFrom, to: $to) {
      contributionCalendar {
        totalContributions
        weeks {
          firstDay
          contributionDays { date contributionCount contributionLevel }
        }
      }
    }
  }
}
"""


def fetch():
    now = datetime.now(timezone.utc)
    token = os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GH_TOKEN is required to fetch GitHub profile data")
    variables = {
        "login": USER,
        "from": f"{now.year}-01-01T00:00:00Z",
        "calendarFrom": (now - timedelta(days=365)).isoformat(),
        "to": now.isoformat(),
    }
    user = None
    cursor = None
    while True:
        variables["after"] = cursor
        request = urllib.request.Request(
            "https://api.github.com/graphql",
            data=json.dumps({"query": QUERY, "variables": variables}).encode(),
            headers={"Authorization": f"Bearer {token}", "User-Agent": USER},
        )
        with urllib.request.urlopen(request, timeout=30) as response:
            result = json.load(response)
        if "errors" in result:
            raise RuntimeError(result["errors"])
        page = result["data"]["user"]
        if page is None:
            raise RuntimeError(f"GitHub user {USER!r} was not found")
        if user is None:
            user = page
        else:
            user["repositories"]["nodes"].extend(page["repositories"]["nodes"])
        page_info = page["repositories"]["pageInfo"]
        if not page_info["hasNextPage"]:
            return user
        cursor = page_info["endCursor"]


def text(x, y, size, value, font=SANS, fill=WHITE, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>'
            f'{html.escape(str(value))}</text>')


def definitions():
    return (
        '<defs>'
        '<linearGradient id="space" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#170b3d"/><stop offset=".55" stop-color="#2b174f"/>'
        '<stop offset="1" stop-color="#11082e"/></linearGradient>'
        '<linearGradient id="fold" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{PINK}"/><stop offset=".48" stop-color="{PURPLE}"/>'
        f'<stop offset="1" stop-color="{CYAN}"/></linearGradient>'
        '<linearGradient id="veil" x1="0" y1="0" x2="1" y2="0">'
        '<stop offset="0" stop-color="#140a35" stop-opacity=".92"/>'
        '<stop offset=".54" stop-color="#140a35" stop-opacity=".32"/>'
        '<stop offset="1" stop-color="#140a35" stop-opacity="0"/></linearGradient>'
        '</defs>'
    )


def board(width, height, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
            f'viewBox="0 0 {width} {height}">\n{definitions()}'
            f'<rect width="{width}" height="{height}" fill="url(#space)"/>\n'
            f'{body}\n</svg>\n')


def header(width, height, name_size):
    def sx(value):
        return int(value * width / 900)

    def sy(value):
        return int(value * height / 320)

    contours = []
    for i in range(7):
        y = 112 + i * 13
        contours.append(
            f'<path d="M0 {sy(y)}C{sx(145)} {sy(y - 64)} {sx(232)} {sy(y + 95)} '
            f'{sx(363)} {sy(y + 23)}S{sx(588)} {sy(y - 81)} {sx(706)} {sy(y + 3)}'
            f'S{sx(835)} {sy(y + 73)} {width} {sy(y - 2)}" fill="none" '
            f'stroke="{PURPLE if i % 2 else CYAN}" stroke-opacity=".42" stroke-width="{max(1, sx(1.2))}"/>'
        )
    body = (
        f'<path d="M0 {sy(177)}C{sx(132)} {sy(76)} {sx(233)} {sy(101)} {sx(339)} {sy(169)}'
        f'S{sx(527)} {sy(252)} {sx(644)} {sy(145)}S{sx(794)} {sy(75)} {width} {sy(151)}'
        f'V{height}H0Z" fill="#51205f" opacity=".9"/>'
        + f'<path d="M0 {sy(250)}C{sx(133)} {sy(151)} {sx(213)} {sy(142)} {sx(315)} {sy(212)}'
        f'S{sx(476)} {sy(300)} {sx(591)} {sy(215)}S{sx(784)} {sy(112)} {width} {sy(197)}'
        f'V{height}H0Z" fill="url(#fold)" opacity=".62">'
        '<animate attributeName="opacity" values=".48;.68;.48" dur="11s" repeatCount="indefinite"/></path>'
        + f'<path d="M0 {sy(289)}C{sx(155)} {sy(211)} {sx(266)} {sy(220)} {sx(366)} {sy(275)}'
        f'S{sx(576)} {sy(330)} {sx(697)} {sy(253)}S{sx(843)} {sy(198)} {width} {sy(230)}'
        f'V{height}H0Z" fill="#201343" opacity=".92"/>'
        + "".join(contours)
        + '<g opacity=".72">'
        + f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-sy(5)};0 0" '
        'dur="12s" repeatCount="indefinite"/>'
        + f'<path d="M0 {sy(213)}C{sx(173)} {sy(123)} {sx(275)} {sy(275)} {sx(414)} {sy(203)}'
        f'S{sx(638)} {sy(104)} {sx(762)} {sy(184)}S{sx(850)} {sy(247)} {width} {sy(164)}" '
        f'fill="none" stroke="{GOLD}" stroke-opacity=".72" stroke-width="{max(1, sx(1.5))}"/>'
        + '</g>'
        + f'<path d="M0 {sy(195)}C{sx(182)} {sy(119)} {sx(297)} {sy(289)} {sx(470)} {sy(199)}'
        f'S{sx(706)} {sy(97)} {width} {sy(180)}" fill="none" stroke="{PINK}" stroke-opacity=".68" '
        'stroke-width="1.2" stroke-dasharray="2 12">'
        '<animate attributeName="stroke-dashoffset" values="0;-28" dur="9s" repeatCount="indefinite"/></path>'
        + f'<rect width="{width}" height="{height}" fill="url(#veil)"/>'
        + text(sx(42), sy(166), name_size, USER, SERIF, WHITE, 'font-weight="bold"')
        + text(sx(46), sy(211), 15 if width > 600 else 12, TAGLINE, SERIF, "#f3d8c5")
    )
    return board(width, height, body)


def section_banner(title, subtitle):
    body = (f'<path d="M34 61C170 38 248 78 378 58S620 45 786 60" '
            f'fill="none" stroke="url(#fold)" stroke-opacity=".75" stroke-width="1.4"/>'
            + text(42, 43, 22, title, SERIF, WHITE, 'font-weight="bold"')
            + text(778, 41, 11, subtitle, fill=MINT,
                   extra='text-anchor="end" font-weight="bold" letter-spacing="1"'))
    return board(820, 82, body)


def project_row(number, title, description, stars):
    size = min(27, int(520 / max(len(title), 1)))
    lines = wrap_description(description)
    body = (text(42, 40, 11, f"{number:02d}", fill=MINT, extra='font-weight="bold"')
            + text(82, 49, size, title, SERIF, WHITE, 'font-weight="bold"')
            + text(782, 43, 12, f"{stars} stars", fill=GOLD, extra='text-anchor="end"')
            + text(82, 78, 13, lines[0], fill=MUTED))
    if len(lines) > 1:
        body += text(82, 97, 13, lines[1], fill=MUTED)
    body += f'<path d="M34 124C222 121 495 127 786 123" fill="none" stroke="#594174" stroke-opacity=".7"/>'
    return board(820, 138, body)


def wrap_description(description):
    description = " ".join((description or "Description not set.").split())
    return textwrap.wrap(description, width=92, max_lines=2, placeholder="...")


def stats_panel(width, stats, year):
    columns = 3
    rows = (len(stats) + columns - 1) // columns
    cell = (width - 72) // columns
    row_step = 48
    body = (f'<path d="M0 57C{int(width * .23)} 15 {int(width * .38)} 78 '
            f'{int(width * .6)} 39S{int(width * .82)} 15 {width} 55" '
            f'fill="none" stroke="url(#fold)" stroke-opacity=".32" stroke-width="1.4"/>'
            + text(34, 37, 17, "ACTIVITY", SERIF, WHITE, 'font-weight="bold"')
            + text(width - 34, 36, 10, f"YEAR / {year}", fill=MINT,
                   extra='text-anchor="end" font-weight="bold" letter-spacing="1"'))
    for i, (label, value) in enumerate(stats):
        x, y = 36 + (i % columns) * cell, 77 + (i // columns) * row_step
        body += (text(x, y + 9, 9, label, fill=MUTED, extra='font-weight="bold" letter-spacing="1"')
                 + text(x, y + 37, 24, value, SERIF, WHITE, 'font-weight="bold"'))
    return board(width, 77 + rows * row_step + 24, body)


def contribution_panel(width, calendar_data):
    weeks = calendar_data["weeks"]
    step = 13 if width > 600 else 9
    square = 10 if width > 600 else 7
    grid_width = max(len(weeks) * step - (step - square), step)
    grid_x = (width - grid_width) // 2
    grid_y = 66
    body = (text(34, 35, 11, "CONTRIBUTIONS / LAST 12 MONTHS", fill=CYAN,
                  extra='font-weight="bold" letter-spacing="1"')
             + text(width - 34, 35, 10,
                    f'{calendar_data["totalContributions"]} TOTAL', fill=PINK,
                    extra='text-anchor="end" font-weight="bold" letter-spacing="1"')
             + f'<path d="M34 47C{int(width * .23)} 31 {int(width * .6)} 59 {width - 34} 43" '
             'fill="none" stroke="url(#fold)" stroke-opacity=".45" stroke-width="1"/>')

    previous_month = None
    for week_index, week in enumerate(weeks):
        first_day = datetime.strptime(week["firstDay"], "%Y-%m-%d")
        month = first_day.strftime("%b").upper()
        if month != previous_month:
            month_x = grid_x + week_index * step
            anchor = 'text-anchor="end"' if month_x > width - 24 else ""
            body += text(month_x, grid_y - 7, 8, month, fill=MUTED, extra=anchor)
            previous_month = month
        for day_index, day in enumerate(week["contributionDays"]):
            colour = LEVEL_COLOURS.get(day["contributionLevel"], LEVEL_COLOURS["NONE"])
            x, y = grid_x + week_index * step, grid_y + day_index * step
            body += f'<rect x="{x}" y="{y}" width="{square}" height="{square}" rx="1.3" fill="{colour}"/>'

    if width > 600:
        day_labels = ("S", "M", "T", "W", "T", "F", "S")
        for day_index, label in enumerate(day_labels):
            body += text(grid_x - 17, grid_y + day_index * step + square, 7, label, fill="#8175ae")
    return board(width, grid_y + step * 7 + 20, body)


def write(path, content):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as file:
        file.write(content)


def build(user, year):
    nodes = user["repositories"]["nodes"]
    shown = [r for r in nodes if r["name"] not in HIDE and not r["isArchived"]
             and (not r["isFork"] or r["name"] in SHOW_FORKS)]
    shown.sort(key=lambda r: ORDER.index(r["name"]) if r["name"] in ORDER else len(ORDER))
    if not shown:
        raise SystemExit("No projects found, nothing changed")

    links, files = [], set()
    for number, repo in enumerate(shown, 1):
        name = repo["name"]
        title = TITLES.get(name, name)
        path = f"assets/cards/{name}.svg"
        write(path, project_row(number, title, repo.get("description", ""),
                                repo["stargazerCount"]))
        files.add(f"{name}.svg")
        links.append(f'<a href="{repo["url"]}"><img src="{path}" width="100%" alt="{html.escape(title)}"></a>')
    for old in os.listdir("assets/cards"):
        if old.endswith(".svg") and old not in files:
            os.remove(f"assets/cards/{old}")

    own = [r for r in nodes if not r["isFork"]]
    done = user["contributionsCollection"]
    stats = [("PUBLIC REPOS", len(own)), ("STARS", sum(r["stargazerCount"] for r in own)),
             ("FOLLOWERS", user["followers"]["totalCount"]), ("COMMITS", done["totalCommitContributions"]),
             ("PULL REQUESTS", done["totalPullRequestContributions"]), ("ISSUES", done["totalIssueContributions"])]
    write("assets/header.svg", header(900, 320, 82))
    write("assets/header-narrow.svg", header(480, 270, 46))
    write("assets/sections/projects.svg", section_banner("PROJECTS", f"{len(shown)} REPOSITORIES"))
    calendar_data = user["rollingContributions"]["contributionCalendar"]
    write("assets/stats.svg", stats_panel(820, stats, year))
    write("assets/stats-narrow.svg", stats_panel(480, stats, year))
    write("assets/contributions.svg", contribution_panel(820, calendar_data))
    write("assets/contributions-narrow.svg", contribution_panel(480, calendar_data))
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
