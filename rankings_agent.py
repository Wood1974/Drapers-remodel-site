"""
Drapers Homes rankings agent (weekly).
Measures Google Search Console rankings + Instagram/Facebook post performance,
writes a report to reports/YYYY-MM-DD.md, and appends new high-potential topics
to content/topics.json so the posting agent doubles down on what works.

Env vars (GitHub Actions secrets):
  ANTHROPIC_API_KEY        - Claude API key
  META_ACCESS_TOKEN        - same System User token as the posting agent
  IG_USER_ID, FB_PAGE_ID   - same as posting agent
  GSC_SERVICE_ACCOUNT_JSON - full JSON key of a Google service account added to
                             Search Console (optional; Google section skipped if absent)
  GSC_SITES                - comma-separated, e.g. "sc-domain:drapershomes.com"
"""

import json
import os
import urllib.parse
import urllib.request
from datetime import date, timedelta

GRAPH = "https://graph.facebook.com/v25.0"
TOKEN = os.environ.get("META_ACCESS_TOKEN", "")
IG_USER_ID = os.environ.get("IG_USER_ID", "")
FB_PAGE_ID = os.environ.get("FB_PAGE_ID", "")
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
GSC_JSON = os.environ.get("GSC_SERVICE_ACCOUNT_JSON", "")
GSC_SITES = [s.strip() for s in os.environ.get("GSC_SITES", "").split(",") if s.strip()]
TOPICS_PATH = "content/topics.json"


def graph_get(path: str, params: dict) -> dict:
    params = {**params, "access_token": TOKEN}
    url = f"{GRAPH}/{path}?{urllib.parse.urlencode(params)}"
    with urllib.request.urlopen(url, timeout=60) as resp:
        return json.load(resp)


def google_rankings() -> str:
    """Top queries by clicks with avg position, last 28 days, per site."""
    if not GSC_JSON or not GSC_SITES:
        return "_Google Search Console not configured (GSC_SERVICE_ACCOUNT_JSON / GSC_SITES missing)._"
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    creds = service_account.Credentials.from_service_account_info(
        json.loads(GSC_JSON),
        scopes=["https://www.googleapis.com/auth/webmasters.readonly"],
    )
    svc = build("searchconsole", "v1", credentials=creds, cache_discovery=False)
    end = date.today()
    start = end - timedelta(days=28)
    out = []
    for site in GSC_SITES:
        body = {
            "startDate": start.isoformat(),
            "endDate": end.isoformat(),
            "dimensions": ["query"],
            "rowLimit": 25,
        }
        rows = (
            svc.searchanalytics()
            .query(siteUrl=site, body=body)
            .execute()
            .get("rows", [])
        )
        out.append(f"### {site} (last 28 days)")
        if not rows:
            out.append("No data.")
            continue
        out.append("| Query | Clicks | Impressions | Avg position |")
        out.append("|---|---|---|---|")
        for r in rows:
            out.append(
                f"| {r['keys'][0]} | {r['clicks']:.0f} | "
                f"{r['impressions']:.0f} | {r['position']:.1f} |"
            )
    return "\n".join(out)


def instagram_performance() -> str:
    media = graph_get(
        f"{IG_USER_ID}/media",
        {"fields": "id,caption,timestamp,like_count,comments_count", "limit": 10},
    ).get("data", [])
    if not media:
        return "_No recent Instagram posts._"
    lines = ["| Posted | Reach | Likes | Comments | Saves | Caption (start) |", "|---|---|---|---|---|---|"]
    for m in media:
        reach = saves = "-"
        try:
            ins = graph_get(f"{m['id']}/insights", {"metric": "reach,saved"}).get("data", [])
            for metric in ins:
                val = metric.get("values", [{}])[0].get("value", "-")
                if metric.get("name") == "reach":
                    reach = val
                elif metric.get("name") == "saved":
                    saves = val
        except Exception:
            pass
        cap = (m.get("caption") or "").replace("\n", " ").replace("|", " ")[:60]
        lines.append(
            f"| {m.get('timestamp', '')[:10]} | {reach} | {m.get('like_count', '-')} "
            f"| {m.get('comments_count', '-')} | {saves} | {cap} |"
        )
    return "\n".join(lines)


def facebook_performance() -> str:
    posts = graph_get(
        f"{FB_PAGE_ID}/posts",
        {
            "fields": "id,message,created_time,insights.metric(post_impressions_unique)",
            "limit": 10,
        },
    ).get("data", [])
    if not posts:
        return "_No recent Facebook posts._"
    lines = ["| Posted | Reach | Message (start) |", "|---|---|---|"]
    for p in posts:
        reach = "-"
        ins = (p.get("insights") or {}).get("data", [])
        if ins:
            reach = ins[0].get("values", [{}])[0].get("value", "-")
        msg = (p.get("message") or "").replace("\n", " ").replace("|", " ")[:60]
        lines.append(f"| {p.get('created_time', '')[:10]} | {reach} | {msg} |")
    return "\n".join(lines)


def claude_analysis(report_body: str) -> dict:
    """Return {'summary': str, 'new_topics': [{'topic':..., 'notes':...}]}"""
    prompt = (
        "You are the marketing analyst for Drapers Homes, a luxury custom home builder "
        "in Utah's Wasatch Back. Below is this week's performance data (Google Search "
        "Console rankings and Instagram/Facebook post metrics).\n\n"
        f"{report_body}\n\n"
        "Respond ONLY with JSON, no markdown fences, in this shape:\n"
        '{"summary": "5-8 sentence analysis: what ranked/performed, what to do more of, '
        'what to cut", "new_topics": [{"topic": "...", "notes": "..."}]}\n'
        "Rules: 2-3 new_topics max, each directly motivated by the data (e.g. a query "
        "we rank position 8-15 for that a post could push, or a post theme that "
        "outperformed). No fair-housing-sensitive angles."
    )
    body = json.dumps({
        "model": "claude-sonnet-4-6",
        "max_tokens": 1500,
        "messages": [{"role": "user", "content": prompt}],
    }).encode()
    req = urllib.request.Request(
        "https://api.anthropic.com/v1/messages",
        data=body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "x-api-key": ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
        },
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.load(resp)
    text = "\n".join(
        b.get("text", "") for b in data.get("content", []) if b.get("type") == "text"
    ).strip()
    text = text.replace("```json", "").replace("```", "").strip()
    return json.loads(text)


def main() -> None:
    today = date.today().isoformat()
    sections = [
        f"# Rankings report — {today}",
        "## Google Search Console",
        google_rankings(),
        "## Instagram",
        instagram_performance(),
        "## Facebook Page",
        facebook_performance(),
    ]
    report_body = "\n\n".join(sections)

    analysis = {"summary": "Analysis unavailable.", "new_topics": []}
    try:
        analysis = claude_analysis(report_body)
    except Exception as e:
        print(f"Claude analysis failed: {e}")

    report = report_body + "\n\n## Analysis & next moves\n\n" + analysis.get("summary", "")
    new_topics = analysis.get("new_topics", [])
    if new_topics:
        report += "\n\n**Topics queued for the posting agent:**\n" + "\n".join(
            f"- {t['topic']}" for t in new_topics
        )
        topics = json.load(open(TOPICS_PATH, encoding="utf-8"))
        for t in new_topics:
            topics["topics"].append(
                {"topic": t["topic"], "notes": t.get("notes", "from rankings agent"),
                 "image_url": "", "used": False}
            )
        with open(TOPICS_PATH, "w", encoding="utf-8") as f:
            json.dump(topics, f, indent=2, ensure_ascii=False)
            f.write("\n")

    os.makedirs("reports", exist_ok=True)
    path = f"reports/{today}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(report + "\n")
    print(f"Wrote {path}; added {len(new_topics)} topics.")


if __name__ == "__main__":
    main()
