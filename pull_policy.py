"""Presenter pull tool for the DevFest Miami workshop.

Lists the audience policies submitted to the Vercel inbox, lets the
presenter pick one, and saves it as a policy file ready for run_audience.py.

Usage:
    python3 pull_policy.py                 # list, prompt for a number, save policy.json
    python3 pull_policy.py 2               # pick submission #2 directly
    python3 pull_policy.py --list          # list only

Environment:
    INBOX_URL   base URL of the worksheet site (default https://pollard-worksheet.vercel.app)
    PRESENTER_KEY  presenter key for the inbox (default devfest2026)
"""
import json
import os
import sys
import urllib.request

BASE = os.environ.get("INBOX_URL", "https://pollard-worksheet.vercel.app").rstrip("/")
KEY = os.environ.get("PRESENTER_KEY", "devfest2026")


def fetch_items():
    req = urllib.request.Request(BASE + "/api/list", headers={"x-presenter-key": KEY})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["items"]


def describe(i, it):
    p = it["policy"]
    motifs = ", ".join(sorted(p.get("motifs", {}).keys()))
    return (f"{i}. {p.get('title') or '(untitled)'} [{p.get('medium')}] "
            f"motifs: {motifs} | denied: {', '.join(p.get('denied_terms') or []) or 'none'} "
            f"| budget: {(p.get('budget') or {}).get('max_proposals')} proposals, "
            f"cap {(p.get('budget') or {}).get('max_total_cost')} | at {it.get('uploadedAt')}")


def main():
    items = fetch_items()
    if not items:
        print("Inbox is empty - no submissions yet.")
        return
    for i, it in enumerate(items, 1):
        print(describe(i, it))
    if "--list" in sys.argv:
        return
    pick = None
    for a in sys.argv[1:]:
        if a.isdigit():
            pick = int(a)
    if pick is None:
        pick = int(input("Pick a submission number: "))
    if not (1 <= pick <= len(items)):
        print("Out of range.")
        sys.exit(1)
    policy = items[pick - 1]["policy"]
    with open("policy.json", "w", encoding="utf-8") as f:
        json.dump(policy, f, indent=2)
    print(f"Saved policy.json: {policy.get('title') or '(untitled)'}")
    print("Run it with: python3 run_audience.py policy.json runs/run_audience gpt-oss:120b-cloud")


if __name__ == "__main__":
    main()
