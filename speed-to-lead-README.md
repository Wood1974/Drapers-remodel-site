# Drapers Remodel — Lead Notifier + CRM

When someone submits the remodel landing-page form, this service:

1. **Saves the lead** to `leads.db` so it shows in your CRM dashboard.
2. **Alerts you instantly** — with the lead's name, phone, project, and a
   tap-to-call button — across whatever channels you turn on.
3. **Flags repeats** from the same number so you don't chase anyone twice.

That's it. **Nothing is sent to the lead.** You make every call and text
yourself. (The full auto text-back + follow-up sequence is still in the code,
switched off by `NOTIFY_ONLY=true` — flip it to `false` anytime to enable it.)

---

## How you get alerted — pick any combination

| Channel | Cost | Notes |
|---|---|---|
| **ntfy push** | **Free** | Recommended. Instant push to your phone, no account, **Call button built into the notification.** |
| SMS to your cell | ~$1.15/mo + pennies | Optional. Needs a Twilio number. |
| Email | Free | Gmail app password. |

You can run on **ntfy alone** and pay nothing. Everything else (Flask, SQLite)
runs on a $5 VPS.

---

## Setup (5 minutes — free path)

### 1. ntfy (free push)
- Install the **ntfy** app (iOS/Android), or use ntfy.sh in a browser.
- Pick a long, unguessable topic name and **subscribe to it** in the app.
- Put that same topic in `.env` as `NTFY_TOPIC`. (Anyone who knows the topic can
  read your alerts, so make it random.)

### 2. (Optional) SMS and/or email
- SMS: make a Twilio account, buy a number, fill in `OWNER_PHONE` + the 3 Twilio values.
- Email: Gmail → 2FA → **App Password**, put it in `SMTP_PASS`, set `OWNER_EMAIL`.

### 3. Configure + install
```bash
cp .env.example .env        # then edit .env
pip install -r requirements.txt
```

### 4. Run it
```bash
python app.py                                           # quick test
gunicorn --workers 2 --bind 0.0.0.0:8000 app:app        # production
```

---

## Wire up the landing page (one line)

In `drapers-remodel-landing.html`, change the form's action from Web3Forms to your server:

```html
<!-- before -->
<form id="leadForm" action="https://api.web3forms.com/submit" method="POST">
<!-- after -->
<form id="leadForm" action="https://YOUR-DOMAIN/lead" method="POST">
```

The page's existing JavaScript already POSTs the form and shows the "thanks" message —
nothing else changes. The hidden `source: remodel-landing` field rides along so every
lead is tagged. (You can delete the Web3Forms `access_key` line; this server ignores it.)

---

## Test it from your iPhone (before buying a domain)

```bash
# install ngrok, then:
ngrok http 8000
```
Use the `https://....ngrok.io` URL as your landing-page form action to test the
whole flow with your own phone — submit the form, watch the ntfy push land.

---

## Keep it running (systemd)

`/etc/systemd/system/speed-to-lead.service`:
```ini
[Unit]
Description=Drapers Lead Notifier
After=network.target

[Service]
WorkingDirectory=/home/USER/speed-to-lead
ExecStart=/usr/bin/gunicorn --workers 2 --bind 0.0.0.0:8000 app:app
Restart=always
EnvironmentFile=/home/USER/speed-to-lead/.env

[Install]
WantedBy=multi-user.target
```
```bash
sudo systemctl enable --now speed-to-lead
```
Put Caddy or Nginx in front for HTTPS on your domain.

---

## The data

Every lead lands in `leads.db` (SQLite) with a `status`:
`new → texted → nudged_1 → nudged_2`, or `replied / booked / duplicate`.
That table is the foundation for the unified CRM dashboard — the next component.

Inspect anytime:
```bash
sqlite3 leads.db "SELECT id,name,phone,project_type,status FROM leads ORDER BY id DESC LIMIT 20;"
```

---

## Tuning

- Edit the text/email wording at the top of `app.py` (the `TXT_*` / `EMAIL_*` templates).
- Change timing with `NUDGE_1_MIN` / `NUDGE_2_MIN` in `.env`.
- Quiet hours (`QUIET_START`/`QUIET_END`) hold nudges overnight; the instant text-back
  always fires since they just submitted.

---

## CRM Dashboard

A separate, mobile-first dashboard reads the same `leads.db` so you're never
living in `sqlite3` on the command line. It's its own service on its own port —
if it ever crashes, lead capture keeps running untouched.

What you get: live pipeline with stats (new today / awaiting reply / booked /
pipeline $), filter chips, search, tap-to-call & tap-to-text on every lead, and
a detail view to set status, estimated job value, and notes. "Replied" leads
float to the top and glow brass — those are the ones who need you now. It
auto-refreshes every 45 seconds.

### Run it
```bash
# pick a login token first
echo "DASH_TOKEN=your-long-random-string" >> .env

gunicorn --workers 2 --bind 0.0.0.0:8001 dashboard:app
```
Open `http://YOUR-DOMAIN:8001/` on your phone, enter the token once, done.
(Put it behind HTTPS with Caddy/Nginx, same as the main service.)

### Preview without deploying
Just open `dashboard.html` in any browser. If it can't reach the API it loads
demo leads so you can see exactly how it looks and feels first. The moment it's
served by `dashboard.py`, it switches to your real data.

### Note on the two services
- `app.py` (port 8000) — catches leads, sends texts. Don't touch it.
- `dashboard.py` (port 8001) — reads/writes the same DB, adds `notes` + `value`
  columns automatically and flips the DB into WAL mode so both can run at once.

---

## Where this goes next

- **CRM dashboard** — read this same DB, pipeline view, mark booked/won.
- **AI qualification** — Claude reads the details and drafts a tailored first text
  (optional layer; keeps the instant template as the fast fallback).
- **Voice** — Twilio + an AI receptionist to actually call, the full Wonderly move.
