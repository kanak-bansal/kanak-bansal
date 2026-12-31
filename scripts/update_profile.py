"""Refresh the stats cards and the dynamic README sections from the GitHub API.

Needs GITHUB_TOKEN. Uses only the standard library. Each output is built on its
own, so one failure leaves that file as it was and the others still update.
"""
import json
import os
import re
import sys
import time
import urllib.request
from collections import Counter
from datetime import date
from pathlib import Path

from svg import ACCENT, LINE, MUTED, PANEL, TEXT, svg, text

LOGIN = "kanak-bansal"
OWN_ORGS = ["CtrlAltDuo", "cloud-project2026"]  # team repos: not counted as upstream work
TEAM_REPOS = [("CtrlAltDuo", "CodeBlue"), ("CtrlAltDuo", "OnSite"), ("CtrlAltDuo", "Aria"),
              ("cloud-project2026", "quantum_cryptography")]
ROOT = Path(__file__).resolve().parent.parent
GENERATED = ROOT / "assets" / "generated"

TYPING_URL = ("https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=500&size=20&duration=2800&pause=900"
              "&color=3FB950&center=true&vCenter=true&width=560&height=40&lines=Building+intelligent+applications;"
              "Designing+scalable+backend+systems;Exploring+post-quantum+security;Contributing+to+open+source")

# Colour belongs to the language, not its rank. Checked for colour-blind separation on #0d1117.
LANG_COLOURS = {"TypeScript": "#388bfd", "Python": "#bb8009", "JavaScript": "#a371f7", "CSS": "#2ea043", "HTML": "#db61a2"}
OTHER = "#6e7681"

LANGS = "languages(first:20){edges{size node{name}}}"
QUERY = """query($login:String!,$prs:String!){
  user(login:$login){
    contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
    repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){nodes{nameWithOwner %s}}
  }
  search(query:$prs,type:ISSUE,first:100){nodes{... on PullRequest{
    title url state createdAt mergedAt repository{nameWithOwner}}}}
  %s
}""" % (LANGS, " ".join(f'team{i}:repository(owner:"{o}",name:"{n}"){{nameWithOwner {LANGS}}}' for i, (o, n) in enumerate(TEAM_REPOS)))


def fetch(request, attempts=3):
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                return response.read()
        except OSError:
            if attempt == attempts - 1:
                raise
            time.sleep(5 * (attempt + 1))


def load():
    search = f"author:{LOGIN} type:pr is:public sort:created-desc -user:{LOGIN} " + " ".join(f"-org:{o}" for o in OWN_ORGS)
    body = json.dumps({"query": QUERY, "variables": {"login": LOGIN, "prs": search}}).encode()
    request = urllib.request.Request("https://api.github.com/graphql", body, {
        "Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json", "User-Agent": "profile-readme"})
    result = json.loads(fetch(request))
    if result.get("errors"):
        print(f"::warning::GitHub API: {result['errors'][0]['message']}")
    if not (result.get("data") or {}).get("user"):
        raise RuntimeError("GitHub API returned no user data")
    return result["data"]


def days_of(data):
    weeks = data["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return sorted((d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"])


def pull_requests(data):
    # GitHub returns null for entries the token cannot read.
    return [p for p in data["search"]["nodes"] if p]


def streaks(days):
    """Return (current, longest) runs of active days. An empty today does not end the current run."""
    longest = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        longest = max(longest, run)
    counts = [c for _, c in days]
    if counts and not counts[-1]:
        counts.pop()
    current = 0
    for count in reversed(counts):
        if not count:
            break
        current += 1
    return current, longest


def pretty(day, year=False):
    d = date.fromisoformat(day[:10])
    return f"{d.day} {d:%b %Y}" if year else f"{d.day} {d:%b}"


def tiles(title, hero, hero_label, rest):
    body = text(24, 34, title, 14.5, MUTED) + text(24, 96, hero, 52, weight=600) + text(24, 122, hero_label, 14.5)
    body += f'<rect class="grow" x="24" y="142" width="364" height="2" fill="{ACCENT}"/>'
    for i, (value, label) in enumerate(rest):
        x = 24 + i * 124
        body += text(x, 178, value, 24, weight=600) + text(x, 198, label, 13, MUTED)
    return svg(412, 218, body, f"{title}. {hero} {hero_label}. " + ", ".join(f"{v} {l}" for v, l in rest),
               ".grow{transform-origin:24px 0;animation:g 1.2s ease-out}@keyframes g{from{transform:scaleX(0)}}")


def upstream_card(data):
    prs = pull_requests(data)
    merged = [p for p in prs if p["state"] == "MERGED"]
    live = [p for p in prs if p["state"] != "CLOSED"]
    return tiles("Upstream open source", len(merged), "pull requests merged", [
        (sum(p["state"] == "OPEN" for p in prs), "in review"),
        (len({p["repository"]["nameWithOwner"] for p in live}), "projects")])


def streak_card(data):
    days = days_of(data)
    current, longest = streaks(days)
    return tiles("Streak, past 12 months", current, "day in a row" if current == 1 else "days in a row", [
        (longest, "longest streak"), (sum(c > 0 for _, c in days), "active days"),
        (max(c for _, c in days), "best day")])


def languages_card(data, narrow=False):
    sizes, repos = Counter(), {}
    nodes = data["user"]["repositories"]["nodes"] + [data.get(f"team{i}") for i in range(len(TEAM_REPOS))]
    for repo in filter(None, nodes):
        repos[repo["nameWithOwner"]] = repo
    repos.pop(f"{LOGIN}/{LOGIN}", None)  # this repository is not a project
    for repo in repos.values():
        for edge in repo["languages"]["edges"]:
            name = edge["node"]["name"]
            sizes[name if name in LANG_COLOURS else "Other"] += edge["size"]
    total = sum(sizes.values())
    if not total:
        raise RuntimeError("no language data")
    rows = sorted(sizes.items(), key=lambda kv: (kv[0] == "Other", -kv[1]))
    w = 420 if narrow else 832
    span, x, body = w - 48, 24.0, text(24, 34, f"Languages across {len(repos)} project repositories, by bytes", 14.5, MUTED)
    columns = 2 if narrow else 3
    for i, (name, size) in enumerate(rows):
        width, colour = span * size / total, LANG_COLOURS.get(name, OTHER)
        body += f'<rect class="seg" x="{x:.1f}" y="52" width="{max(width - 2, 1):.1f}" height="12" rx="2" fill="{colour}"/>'
        x += width
        kx, ky = 24 + (i % columns) * (span / columns), 96 + (i // columns) * 28
        body += (f'<rect x="{kx:.1f}" y="{ky - 10}" width="10" height="10" rx="2" fill="{colour}"/>'
                 + text(round(kx + 18, 1), ky, name, 14) + text(round(kx + span / columns - 28, 1), ky, f"{size / total:.1%}", 14, MUTED, anchor="end"))
    height = 96 + ((len(rows) - 1) // columns) * 28 + 24
    return svg(w, height, body, "Languages by bytes: " + ", ".join(f"{n} {s / total:.1%}" for n, s in rows),
               ".seg{animation:f .8s ease-out}@keyframes f{from{opacity:0}}")


def contributions_chart(data, narrow=False):
    calendar = data["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [(w["contributionDays"][0]["date"], sum(d["contributionCount"] for d in w["contributionDays"]))
             for w in calendar["weeks"] if w["contributionDays"]]
    if narrow:
        weeks = weeks[-26:]
    w, base, top = (420 if narrow else 832), 178, 78
    peak = max(c for _, c in weeks)
    step, best = (w - 48) / len(weeks), max(range(len(weeks)), key=lambda i: weeks[i][1])
    shown = sum(c for _, c in weeks)
    heading = f"{shown} contributions in the past 6 months, by week" if narrow else f"{calendar['totalContributions']} contributions in the past year, by week"
    body = text(24, 34, heading, 14.5, MUTED) + f'<path d="M24 {base + .5}H{w - 24}" stroke="{LINE}"/>'
    month, last_label = None, -99
    for i, (day, count) in enumerate(weeks):
        x, bw = 24 + i * step, step - 2
        height = (base - top) * count / peak if peak else 0
        if count:
            r = min(4, bw / 2, height)
            body += (f'<path class="bar" d="M{x:.1f} {base}V{base - height + r:.1f}q0 -{r:.1f} {r:.1f} -{r:.1f}h{bw - 2 * r:.1f}q{r:.1f} 0 {r:.1f} {r:.1f}V{base}Z" fill="{ACCENT}"/>')
        else:
            body += f'<rect x="{x:.1f}" y="{base - 2}" width="{bw:.1f}" height="2" fill="{PANEL}"/>'
        if day[:7] != month:
            month = day[:7]
            if x - last_label >= 36 and x < w - 50:
                body += text(round(x, 1), base + 20, f"{date.fromisoformat(day):%b}", 12.5, MUTED)
                last_label = x
    if peak:
        x = 24 + best * step + (step - 2) / 2
        anchor = "end" if x > w - 100 else "start" if x < 100 else "middle"
        edge = min(x + step / 2, w - 24) if anchor == "end" else x
        body += text(round(edge, 1), top - 10, f"{peak} in week of {pretty(weeks[best][0])}", 13, TEXT, anchor=anchor)
    return svg(w, 212, body, heading, f".bar{{transform-origin:0 {base}px;animation:u .9s ease-out}}@keyframes u{{from{{transform:scaleY(0)}}}}")


def md(value):
    """Make a title from another repository safe inside a Markdown table cell."""
    value = re.sub(r"\s+", " ", value).strip()
    value = value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("@", "&#64;")
    return re.sub(r"([\\`*_\[\]|~])", r"\\\1", value)


def merged_table(data):
    merged = sorted((p for p in pull_requests(data) if p["mergedAt"]), key=lambda p: p["mergedAt"], reverse=True)[:6]
    if not merged:
        raise RuntimeError("no merged pull requests returned")
    rows = [f"| [{md(p['repository']['nameWithOwner'])}](https://github.com/{p['repository']['nameWithOwner']}) "
            f"| [{md(p['title'])}]({p['url']}) | {pretty(p['mergedAt'], True)} |" for p in merged]
    return "\n".join(["| Project | Change | Merged |", "| :-- | :-- | :-- |", *rows])


def activity_list(data):
    events = []
    for p in pull_requests(data):  # one line per pull request, at its latest step
        merged = p["mergedAt"]
        events.append((merged or p["createdAt"], "Merged" if merged else "Opened", p))
    events = sorted(events, key=lambda e: e[0], reverse=True)[:6]
    if not events:
        raise RuntimeError("no activity returned")
    return "\n".join(f"- `{pretty(when)}` {verb} [{md(p['title'])}]({p['url']}) in {md(p['repository']['nameWithOwner'])}"
                     for when, verb, p in events)


def replace_section(name, content):
    readme = ROOT / "README.md"
    start, end = f"<!-- {name}:start -->", f"<!-- {name}:end -->"
    source = readme.read_text(encoding="utf-8")
    if source.count(start) != 1 or source.count(end) != 1:
        raise RuntimeError(f"README needs exactly one {name} marker pair")
    head, rest = source.split(start)
    readme.write_text(f"{head}{start}\n{content}\n{end}{rest.split(end)[1]}", encoding="utf-8")


def typing_svg():
    content = fetch(urllib.request.Request(TYPING_URL, headers={"User-Agent": "profile-readme"})).decode()
    if "<svg" not in content[:200] or "</svg>" not in content or "Building intelligent" not in content:
        raise RuntimeError("typing service did not return the expected SVG")
    return content


def main():
    failed = 0

    def step(name, action):
        nonlocal failed
        try:
            action()
            print(f"updated {name}")
        except Exception as error:  # keep the last good file and carry on
            failed += 1
            print(f"::warning::{name} kept its previous version: {error}")

    def save(name, build):
        step(name, lambda: (GENERATED / name).write_text(build(), encoding="utf-8"))

    GENERATED.mkdir(parents=True, exist_ok=True)
    save("typing.svg", typing_svg)
    try:
        data = load()
    except Exception as error:
        print(f"::error::GitHub data unavailable, previous cards kept: {error}")
        return 1
    save("upstream.svg", lambda: upstream_card(data))
    save("streak.svg", lambda: streak_card(data))
    for suffix, narrow in (("", False), ("-narrow", True)):
        save(f"languages{suffix}.svg", lambda: languages_card(data, narrow))
        save(f"contributions{suffix}.svg", lambda: contributions_chart(data, narrow))
    step("merged pull requests", lambda: replace_section("merged", merged_table(data)))
    step("recent activity", lambda: replace_section("activity", activity_list(data)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
