# Social Agent — iPhone/Browser Setup

All steps are done in a browser. No CLI.

## 1. Files → repo (GitHub web UI)

Place in your repo (new repo or a folder in the monorepo — must be repo root for the workflow paths below, so a dedicated repo like `social-agent` is simplest):

- `social_agent.py` → repo root
- `social-agent.yml` → `.github/workflows/social-agent.yml`
- `queue.json` → `content/queue.json`
- `topics.json` → `content/topics.json`

Edit `topics.json`: replace `YOUR-NETLIFY-SITE` image URLs with real ones. Instagram requires a **publicly accessible image URL** — upload photos to a `/media` folder on one of your Netlify sites and use those URLs.

## 2. Secrets (GitHub → repo → Settings → Secrets and variables → Actions)

| Secret | Where to get it |
|---|---|
| `ANTHROPIC_API_KEY` | console.anthropic.com → API Keys |
| `META_ACCESS_TOKEN` | Meta Business Suite → Business Settings → Users → System Users → create one, assign the Page + IG account, generate token with `pages_manage_posts`, `instagram_basic`, `instagram_content_publish`. System User tokens don't expire like user tokens do. |
| `IG_USER_ID` | Graph API Explorer: `GET /{page-id}?fields=instagram_business_account` |
| `FB_PAGE_ID` | Page → About → Page ID |

Instagram account must be a **Business account linked to your Facebook Page**.

## 3. Test from your phone

Repo → Actions → Social Agent → **Run workflow** → set dry run = `true`. Check the log: you'll see the generated caption without anything publishing. When it looks right, run again with dry run = `false`.

## 4. How it runs on its own

- Schedule: Mon/Wed/Fri 9:00 AM MT (edit the cron line in the workflow to change)
- It posts an **approved queue item** first if one exists (`"status": "approved"` in `content/queue.json`)
- Queue empty → it **generates** a post from the next unused topic in `topics.json` using your brand voice, then marks it used and saves the caption it wrote so you have a record
- Everything it posts is committed back to the repo — full audit trail in commit history

## Controlling it

- Want approval control? Only ever add queue items with `"status": "draft"`, and flip to `"approved"` from the GitHub web editor when ready. It never posts drafts.
- Want it fully autonomous? Keep the topic pool stocked; it works through them in order.
- Pause it: repo → Actions → Social Agent → "…" menu → Disable workflow.

## Notes

- No image URL on a topic → Facebook-only text post (Instagram requires an image).
- GitHub Actions scheduled runs can start a few minutes late; that's normal.
- Organic posts aren't subject to Special Ad Category rules, but the generation prompt still avoids fair-housing-sensitive language as a guardrail.
