#!/usr/bin/env python3
"""Email a one-off message (not a newsletter issue) to one newsletter's subscribers.

For occasional notes such as a seasonal greeting. The message lives in
.github/messages/<name>/<series>.html: an HTML fragment whose first line is
<!-- subject: ... -->. It is wrapped in the same masthead and styling as the
issue emails (send_briefing.py) and posted through that series' own Buttondown
account, so readers only get the note for the newsletter they signed up to.

Nothing here runs on push. It is only called from the manually dispatched
.github/workflows/send-message.yml, and its default mode is draft.

Usage: python3 send_message.py <name> --series kidney|ai|pancreas [--send]
       Without --send the email is created as a Buttondown draft (reaches no one;
       use "Send test email" in the dashboard to check it). --send schedules it
       a couple of minutes out, to every subscriber of that series.
Env:   BUTTONDOWN_API_KEY / BUTTONDOWN_API_KEY_AI / BUTTONDOWN_API_KEY_PANCREAS
"""

import datetime
import json
import os
import pathlib
import re
import sys
import urllib.error
import urllib.request

from send_briefing import API_URL, EMAIL_STYLE, SERIES  # same masthead, palette, keys

MESSAGES_DIR = pathlib.Path(__file__).resolve().parent.parent / "messages"
SEND_DELAY_MIN = 2


def main() -> int:
    args = sys.argv[1:]
    send = "--send" in args
    args = [a for a in args if a != "--send"]
    series = ""
    if "--series" in args:
        i = args.index("--series")
        series = args[i + 1] if i + 1 < len(args) else ""
        del args[i : i + 2]
    if len(args) != 1 or series not in SERIES or not re.fullmatch(r"[a-z0-9-]+", args[0]):
        print("Usage: send_message.py <name> --series kidney|ai|pancreas [--send]", file=sys.stderr)
        return 2
    cfg = SERIES[series]

    path = MESSAGES_DIR / args[0] / f"{series}.html"
    if not path.is_file():
        print(f"No {path.relative_to(MESSAGES_DIR.parent)} — nothing to send for {cfg['name']}.")
        return 0
    text = path.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--\s*subject:\s*(.+?)\s*-->\s*", text)
    if not m:
        print(f"{path} must start with <!-- subject: ... -->", file=sys.stderr)
        return 1
    subject, content = m.group(1), text[m.end() :]

    api_key = os.environ.get(cfg["key_env"])
    if not api_key:
        print(f"{cfg['key_env']} not set — skipping {cfg['name']}.")
        return 0

    body = f"""\
{EMAIL_STYLE}
<div class="kw-email" style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif;color:#374151;max-width:640px;margin:0 auto;">
  <div style="background:#1a2332;border-radius:8px 8px 0 0;padding:26px 32px;text-align:center;">
    <div style="font-family:Georgia,serif;color:#ffffff;font-size:21px;font-weight:600;">{cfg['masthead']}</div>
    <div style="color:#b9c6d0;font-size:13px;margin-top:4px;">{cfg['strapline']}</div>
  </div>
  <div style="background:#ffffff;border:1px solid #e2e5ea;border-top:none;border-radius:0 0 8px 8px;padding:28px 32px;">
    {content}
  </div>
</div>
"""

    payload = {"subject": subject, "body": body, "status": "draft"}
    if send:
        at = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(minutes=SEND_DELAY_MIN)
        payload.update(status="scheduled", publish_date=at.strftime("%Y-%m-%dT%H:%M:%SZ"))

    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Authorization": f"Token {api_key}", "Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            out = json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        print(f"Buttondown API error {exc.code}: {exc.read().decode()[:500]}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Buttondown request failed: {exc}", file=sys.stderr)
        return 1
    if send:
        print(f"{cfg['name']}: scheduled '{subject}' (id {out.get('id')}) for {out.get('publish_date')}.")
    else:
        print(f"{cfg['name']}: created draft '{subject}' (id {out.get('id')}). Nothing was sent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
