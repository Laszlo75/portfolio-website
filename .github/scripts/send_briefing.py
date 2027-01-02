#!/usr/bin/env python3
"""Email one Kidney Watch or AI in Medicine Watch issue via the Buttondown API.

Called from .github/workflows/publish.yml after a new briefings/<date>/index.qmd
or ai-watch/<date>/index.qmd is published. Reads the freshly rendered feed
(_site/briefings.xml or _site/ai-watch.xml; feed: type: full, so each item
carries the whole issue), finds the item for the given date, and schedules it as
a Buttondown email a few minutes out.

Each newsletter has its own Buttondown account (free plan; tags are a paid
add-on), so each API key can only ever reach its own subscribers:
  - Kidney Watch: account mk9zhw7w28, key in BUTTONDOWN_API_KEY
  - AI in Medicine Watch: account ai-in-medicine, key in BUTTONDOWN_API_KEY_AI
  - Pancreas Watch: account pancreas-watch, key in BUTTONDOWN_API_KEY_PANCREAS

Scheduling (status="scheduled" + publish_date) is on Buttondown's free plan and
does not require the "live dangerously" send header. Stdlib only — no deps.

Usage: python3 send_briefing.py <YYYY-MM-DD> [--series kidney|ai|pancreas] [--draft]
       --series defaults to kidney.
       --draft posts the email as a Buttondown draft instead of scheduling it,
       so it never reaches subscribers — open it in the dashboard and use
       "Send test email" to check rendering in real inboxes.
Env:   BUTTONDOWN_API_KEY / BUTTONDOWN_API_KEY_AI / BUTTONDOWN_API_KEY_PANCREAS, per series (absent = no-op)
"""

import datetime
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

from defusedxml.ElementTree import parse as parse_xml  # XXE/entity-safe XML parsing

API_URL = "https://api.buttondown.com/v1/emails"
SEND_DELAY_MIN = 5  # schedule slightly ahead so the deployed page is live by send time

SERIES = {
    "kidney": {
        "feed": "_site/briefings.xml",
        "key_env": "BUTTONDOWN_API_KEY",
        "path": "briefings",
        "name": "Kidney Watch",
        "masthead": "Kidney Transplant Watch",
        "strapline": "A weekly watch on new kidney transplantation literature",
    },
    "ai": {
        "feed": "_site/ai-watch.xml",
        "key_env": "BUTTONDOWN_API_KEY_AI",
        "path": "ai-watch",
        "name": "AI in Medicine Watch",
        "masthead": "AI in Medicine Watch",
        "strapline": "A fortnightly watch on clinical AI research",
    },
    "pancreas": {
        "feed": "_site/pancreas-watch.xml",
        "key_env": "BUTTONDOWN_API_KEY_PANCREAS",
        "path": "pancreas-watch",
        "name": "Pancreas Watch",
        "masthead": "Pancreas Watch",
        "strapline": "A monthly watch on pancreas and islet transplantation research",
    },
}

# Mirrors the teal/navy palette and type scale in styles.css. Re-declared here
# (rather than linked) because email clients never fetch the site stylesheet —
# without this, Quarto's kw-overview/kw-ref/callout classes render unstyled.
EMAIL_STYLE = """
<style>
  /* Buttondown's own template forces p/li to 16px/24px and 16px margins with
     !important, so rules that must win here carry !important too. Critical
     layout lives in inline styles in build_body(); this block only refines. */
  .kw-email h2, .kw-email h3 {
    font-family: Georgia, 'Times New Roman', serif;
    color: #1a2332;
  }
  .kw-email h3 {
    font-size: 18px;
    line-height: 24px !important;
    margin: 28px 0 6px !important;
  }
  .kw-email h3 a { color: #1a2332 !important; text-decoration: none; }
  .kw-email p { color: #374151; margin: 0 0 14px !important; }
  .kw-email a { color: #1a7a8a; }
  .kw-email hr {
    border: none;
    border-top: 1px solid #e2e5ea;
    max-width: none;
    width: 100%;
    margin: 24px 0 !important;
  }
  .kw-email .kw-overview {
    border-left: 3px solid #1a7a8a;
    padding: 0 0 0 12px;
    margin: 0 0 20px;
  }
  .kw-email .kw-overview p {
    font-family: Georgia, 'Times New Roman', serif;
    font-size: 17px !important;
    line-height: 26px !important;
    color: #1a2332;
    margin: 0 !important;
  }
  .kw-email .kw-overview::before {
    content: "In brief";
    display: block;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #1a7a8a;
    margin-bottom: 4px;
  }
  .kw-email .kw-ref {
    display: block;
    font-size: 13px;
    line-height: 19px;
    color: #6b7280;
  }
  .kw-email p:has(> .kw-ref) { margin: 0 0 10px !important; }
  .kw-email .kw-ref a { color: #1a7a8a; }
  .kw-email .callout {
    border-left: 3px solid #1a7a8a;
    background: #f2f8f9;
    padding: 8px 12px;
    margin: 0 0 20px;
  }
  .kw-email .callout p {
    margin: 0 !important;
    font-size: 14px !important;
    line-height: 20px !important;
    color: #374151;
  }
  .kw-email .callout-icon-container,
  .kw-email .callout-title-container { display: none; }
  .kw-email .kw-crosspromo { padding: 10px 12px !important; }
  .kw-email .kw-crosspromo p:first-child {
    font-size: 11px !important;
    line-height: 16px !important;
  }
  .kw-email .kw-crosspromo p + p {
    font-size: 15px !important;
    line-height: 22px !important;
  }
  /* Not #more-issues: strip_more_issues() leaves that section's opening tag
     unclosed, so hiding it would also hide the footer appended after it. */
  .kw-email .quarto-listing,
  .kw-email #previous-issues { display: none; }
  @media (max-width: 480px) {
    .kw-email .kw-mast { padding: 12px 14px !important; }
    .kw-email .kw-mast-name { font-size: 17px !important; }
    .kw-email .kw-overview p { font-size: 16px !important; line-height: 25px !important; }
    .kw-email h3 { font-size: 17px; line-height: 23px !important; }
  }
</style>
"""


def absolutize_links(html: str, base: str) -> str:
    """Rewrite relative href/src URLs to absolute against the issue's URL.

    Quarto's feed makes image src absolute but leaves <a href> relative (e.g.
    the "More issues" list and cross-post links render as ../../...), which
    breaks once the HTML is lifted into an email client. Resolve them so every
    internal link points at the live site.
    """

    def repl(m: "re.Match[str]") -> str:
        attr, url = m.group(1), m.group(2)
        if url[:1] == "#" or url.split(":", 1)[0] in ("mailto", "tel", "data"):
            return m.group(0)
        return f'{attr}="{urllib.parse.urljoin(base, url)}"'

    return re.sub(r'(href|src)="([^"]+)"', repl, html)


def strip_more_issues(content: str) -> str:
    """Drop the "More issues" heading and its previous-issues listing entirely.

    CSS alone (display:none) isn't enough — Outlook's Word rendering engine
    ignores embedded <style> blocks, so the heading and unstyled listing cards
    reappeared there even though EMAIL_STYLE hides them. This section is
    always the last thing in a rendered briefing (see briefings/_metadata.yml),
    so cutting from the heading onward removes it for every client.
    """
    return re.sub(
        r'(?:<section[^>]*\bid=["\']more-issues["\'][^>]*>\s*)?'
        r'<h2[^>]*\bid=["\']more-issues["\'][^>]*>.*',
        "",
        content,
        flags=re.S,
    )


def build_body(cfg: dict, subject: str, link: str, content: str) -> str:
    """Wrap one issue's HTML in the email layout sent to Buttondown.

    Buttondown's template already supplies the outer frame (a padded white box)
    and shows the subject as the page heading, so this adds no border, no side
    padding and no repeated title: a compact navy masthead, a one-line link to
    the web version, the issue, and the footer note. Our own furniture uses
    <div>s rather than <p>s so Buttondown's forced p sizes and margins don't
    apply to it. `subject` is kept in the signature for callers.
    """
    return f"""\
{EMAIL_STYLE}
<div class="kw-email" style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;color:#374151;margin:0;padding:0;">
  <div class="kw-mast" style="background:#1a2332;border-radius:6px;padding:16px 20px;text-align:left;">
    <div class="kw-mast-name" style="font-family:Georgia,serif;color:#ffffff;font-size:19px;font-weight:600;line-height:1.25;">{cfg['masthead']}</div>
    <div style="color:#b9c6d0;font-size:13px;line-height:1.4;margin-top:3px;">{cfg['strapline']}</div>
  </div>
  <div style="font-size:14px;line-height:20px;color:#6b7280;margin:10px 0 18px;">
    <a href="{link}" style="color:#1a7a8a;font-weight:600;text-decoration:none;">Read on lszabo.me &rarr;</a>
  </div>
  {content}
  <div style="border-top:1px solid #e2e5ea;margin:24px 0 0;padding-top:12px;font-size:13px;line-height:19px;color:#9ca3af;">
    {cfg['name']} summaries are AI-generated from PubMed and reviewed before publishing — always verify against the primary source.
  </div>
</div>
"""


def main() -> int:
    args = sys.argv[1:]
    draft = "--draft" in args
    args = [a for a in args if a != "--draft"]
    series = "kidney"
    if "--series" in args:
        i = args.index("--series")
        series = args[i + 1] if i + 1 < len(args) else ""
        del args[i : i + 2]
    if len(args) < 1 or series not in SERIES:
        print(
            "Usage: send_briefing.py <YYYY-MM-DD> [--series kidney|ai|pancreas] [--draft]",
            file=sys.stderr,
        )
        return 2
    issue_date = args[0]
    cfg = SERIES[series]
    feed_path = cfg["feed"]

    api_key = os.environ.get(cfg["key_env"])
    if not api_key:
        print(f"{cfg['key_env']} not set — skipping {cfg['name']} send.")
        return 0

    try:
        items = parse_xml(feed_path).getroot().findall(".//item")
    except Exception as exc:  # parse / IO / defused-entity errors — log and bail
        print(f"Could not read {feed_path}: {exc}", file=sys.stderr)
        return 1

    if not items:
        print("Feed has no items — nothing to send.")
        return 0

    # Match the item whose link points at this issue's date; fall back to newest.
    target = next(
        (it for it in items if f"/{cfg['path']}/{issue_date}/" in (it.findtext("link") or "")),
        items[0],
    )

    subject = target.findtext("title") or f"{cfg['name']}: {issue_date}"
    link = target.findtext("link") or f"https://lszabo.me/{cfg['path']}/"
    content = target.findtext("description") or ""
    if not content.strip():
        print("Issue content is empty — skipping send.", file=sys.stderr)
        return 1

    content = absolutize_links(content, link)  # internal links must work in email
    content = strip_more_issues(content)  # unstyled listing cruft, not worth emailing

    body = build_body(cfg, subject, link, content)

    if draft:
        payload = {"subject": subject, "body": body, "status": "draft"}
    else:
        publish_at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
            minutes=SEND_DELAY_MIN
        )
        payload = {
            "subject": subject,
            "body": body,
            "status": "scheduled",
            "publish_date": publish_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        }

    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Token {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            out = json.loads(resp.read().decode())
        if draft:
            print(
                f"Created draft '{subject}' (id {out.get('id')}) — open it in the "
                "Buttondown dashboard and use \"Send test email\" to check rendering."
            )
        else:
            print(
                f"Scheduled '{subject}' (id {out.get('id')}) for "
                f"{out.get('publish_date')} — status {out.get('status')}."
            )
        return 0
    except urllib.error.HTTPError as exc:
        print(f"Buttondown API error {exc.code}: {exc.read().decode()[:500]}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Buttondown request failed: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
