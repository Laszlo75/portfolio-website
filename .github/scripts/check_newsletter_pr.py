#!/usr/bin/env python3
"""Pre-merge guard for newsletter pull requests.

Works out what merging a PR into main will do to subscribers, using the same
rule as the "Email new issues to subscribers" step in publish.yml: a newly
added briefings/, ai-watch/ or pancreas-watch/<date>/index.qmd is emailed
unless the file contains a line starting `email: false`.

It also checks that each new issue and each _state/seen.json is well formed.

Usage: check_newsletter_pr.py BASE_SHA HEAD_SHA
Writes a Markdown report to newsletter-guard.md and to stdout.
Exits 1 if any check fails.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

SERIES = {
    "briefings": {"name": "Kidney Watch", "title_prefix": "Kidney Watch: "},
    "ai-watch": {"name": "AI in Medicine Watch", "title_prefix": "AI in Medicine Watch: "},
    "pancreas-watch": {"name": "Pancreas Watch", "title_prefix": "Pancreas Watch: "},
}
# Same pattern publish.yml uses to find issues to email.
ISSUE_RE = re.compile(r"^(briefings|ai-watch|pancreas-watch)/(\d{4}-\d{2}-\d{2})/index\.qmd$")
# Same test publish.yml uses (grep -qE '^email:[[:space:]]*false').
EMAIL_FALSE_RE = re.compile(r"^email:\s*false", re.M)
MARKER = "<!-- newsletter-email-guard -->"


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def changed_files(base, head):
    """(status, path) for every file the PR changes, compared with the merge base."""
    out = git("diff", "--name-status", "--no-renames", f"{base}...{head}")
    rows = []
    for line in out.splitlines():
        status, path = line.split("\t", 1)
        rows.append((status[0], path))
    return rows


def front_matter(text):
    """Very small YAML front-matter reader: top-level `key: value` lines only."""
    m = re.match(r"---\s*\n(.*?)\n---\s*(\n|$)", text, re.S)
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        km = re.match(r"^([A-Za-z][\w-]*):\s*(.*)$", line)
        if km:
            value = re.sub(r"\s+#.*$", "", km.group(2)).strip()
            fields[km.group(1)] = value.strip('"').strip("'")
    return fields


def check_issue(path, folder, date):
    problems = []
    text = Path(path).read_text(encoding="utf-8")
    fm = front_matter(text)
    if fm is None:
        return ["no front matter block at the top of the file"], text
    prefix = SERIES[folder]["title_prefix"]
    if not fm.get("title", "").startswith(prefix):
        problems.append(f'title should start with "{prefix}"')
    if fm.get("date") != date:
        problems.append(f'date is "{fm.get("date", "")}" but the folder says {date}')
    if not fm.get("description"):
        problems.append("description is missing")
    if not fm.get("categories"):
        problems.append("categories are missing")
    if "email" in fm and fm["email"] not in ("true", "false"):
        problems.append(f'email is "{fm["email"]}"; use exactly `email: false` to keep it site-only')
    if re.search(r"^# ", text[text.find("\n---", 3) + 4:], re.M):
        problems.append("body repeats a top-level `#` heading (the title is already the H1)")
    return problems, text


def check_seen(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"is not valid JSON ({e})"]
    seen = data.get("seen") if isinstance(data, dict) else None
    if not isinstance(seen, list):
        return ['should be an object with a "seen" list']
    problems = []
    bad = [p for p in seen if not (isinstance(p, str) and p.isdigit())]
    if bad:
        problems.append(f"has {len(bad)} entries that are not PMID strings, e.g. {bad[0]!r}")
    dupes = sorted({p for p in seen if seen.count(p) > 1})
    if dupes:
        problems.append(f"repeats {len(dupes)} PMID(s): {', '.join(map(str, dupes[:10]))}")
    return problems


def main():
    base, head = sys.argv[1], sys.argv[2]
    files = changed_files(base, head)
    errors, lines = [], []

    touched = {p.split("/", 1)[0] for _, p in files if p.split("/", 1)[0] in SERIES}
    new_issues = []
    for status, path in files:
        m = ISSUE_RE.match(path)
        if m and status == "A":
            new_issues.append((path, m.group(1), m.group(2)))

    if not touched:
        report = f"{MARKER}\nNo newsletter files changed. Merging this PR sends no email.\n"
        Path("newsletter-guard.md").write_text(report)
        print(report)
        return 0

    # What happens on merge
    sends = []
    for path, folder, date in new_issues:
        name = SERIES[folder]["name"]
        problems, text = check_issue(path, folder, date)
        if EMAIL_FALSE_RE.search(text):
            lines.append(f"- **{name} {date}**: has `email: false`, so it is published on the site only. **No email.**")
        else:
            sends.append(f"{name} {date}")
            lines.append(f"- 📧 **{name} {date}**: merging this PR **emails every {name} subscriber**. This cannot be undone.")
        for p in problems:
            errors.append(f"`{path}`: {p}")

    if not new_issues:
        lines.append("- This PR adds no new issue. It changes existing newsletter files only, so merging it **sends no email** (publish.yml emails newly added issues only).")
    if len(new_issues) > 1:
        lines.append(f"- ⚠️ This PR adds {len(new_issues)} issues, so merging it sends {len(sends)} separate emails.")

    # seen.json files the PR touches
    for folder in sorted(touched):
        seen_path = f"{folder}/_state/seen.json"
        if any(p == seen_path for _, p in files):
            for p in check_seen(seen_path):
                errors.append(f"`{seen_path}` {p}")

    # An issue PR normally only touches its own folder (warning, not a failure).
    if new_issues:
        allowed = {folder for _, folder, _ in new_issues}
        stray = [p for _, p in files if p.split("/", 1)[0] not in allowed]
        if stray:
            shown = ", ".join(f"`{p}`" for p in stray[:8])
            lines.append(f"- ⚠️ An issue PR normally changes only its newsletter folder, but this one also changes {shown}. Check that this is intended.")

    title = "📧 Merging this PR sends email" if sends else "Newsletter check"
    out = [MARKER, f"### {title}", "", *lines, ""]
    if errors:
        out += ["**Problems to fix before merging:**", "", *[f"- {e}" for e in errors], ""]
    else:
        out += ["Front matter and `seen.json` checks passed.", ""]
    out.append("_Posted by the Newsletter email guard check. It updates on every push to this PR._")
    report = "\n".join(out) + "\n"
    Path("newsletter-guard.md").write_text(report)
    print(report)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
