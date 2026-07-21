# Mountain Luxury Snow-Melt — Desktop Deploy

Everything needed to preview, deploy, and update the site from a computer.
The whole project is one folder — move it as a single `.zip` and nothing breaks.

**Files (all belong at the ROOT of whatever you deploy):**

| File | Purpose |
|---|---|
| `index.html` | The entire site — tabs, calculator, all styling and JS inline |
| `og-image.png` | 1200×630 link-preview image |
| `robots.txt` | Crawler rules + sitemap pointer |
| `sitemap.xml` | Single-URL sitemap |
| `netlify.toml` | Publish dir + security headers |
| `DEPLOY.md` | Phone / browser-only instructions |
| `DEPLOY-DESKTOP.md` | This file |

There is no build step, no `npm install`, no dependencies. `index.html` is
fully self-contained — fonts load from Google Fonts, everything else is inline.

---

## Step 1 — Get the folder onto your desktop

Pick whichever is easiest. Transfer the `.zip`, not the loose files.

- **iPhone → Mac:** AirDrop the zip. It lands in `~/Downloads`.
- **iCloud Drive / Google Drive / Dropbox:** save the zip from your phone, open it on desktop.
- **Email:** mail the zip to yourself (it's well under any size limit).

Then unzip it. You should see a single folder containing the files above.

> Keep the folder intact. The site works because `og-image.png`, `robots.txt`,
> and `sitemap.xml` sit next to `index.html` — don't separate them.

## Step 2 — Preview it locally

Double-click `index.html`. It opens in your browser and runs completely — tabs,
sliders, calculator, all of it. No server needed.

Check before deploying:
- All three tabs switch: **The Standard**, **Cost Calculator**, **Partner**
- Adding `#calc` or `#partner` to the address bar opens that tab directly
- Moving a slider updates the numbers and the comparison bars

## Step 3 — Deploy (drag and drop — fastest path)

No Git, no account setup beyond a login.

1. Go to **app.netlify.com/drop**
2. Drag the **folder** (not the individual files, not the zip) onto the page
3. It uploads and goes live in about 20 seconds
4. Netlify hands you a URL like `curious-otter-4821.netlify.app`

That's a real, permanent, HTTPS site. Log in when prompted to claim it to your
account so it doesn't expire.

## Step 4 — Name the site

1. In Netlify: **Site configuration → Change site name**
2. Set it to `mountain-luxury-snowmelt`
3. Live at `https://mountain-luxury-snowmelt.netlify.app`

## Step 5 — Fix URLs (only if you chose a different name)

The placeholder domain `mountain-luxury-snowmelt.netlify.app` appears in three
files. Open each in any text editor (TextEdit, Notepad, VS Code) and
find-and-replace it with your real domain:

| File | What to update |
|---|---|
| `index.html` | canonical, `og:url`, `og:image`, `twitter:image` |
| `robots.txt` | the `Sitemap:` line |
| `sitemap.xml` | the `<loc>` line |

While you're in `index.html`, finish the JSON-LD block — add `streetAddress`
and `postalCode` so the NAP matches the Google Business Profile exactly.

Save, then re-drag the folder to Netlify (**Deploys → Drag and drop** on the
existing site) to push the update.

## Step 6 — Verify and submit

1. Open the live URL; click through all three tabs
2. Test `#calc` and `#partner` deep links
3. Confirm `/robots.txt` and `/sitemap.xml` load
4. Paste the URL into a text or Slack message — the branded preview should appear
5. Submit the sitemap to **Google Search Console** and **Bing Webmaster Tools**
6. Save the folder somewhere permanent (not Downloads) — it's your master copy

---

## Optional — connect Git for versioned updates

Drag-and-drop is fine forever. Use Git if you want history and auto-deploys.

**GitHub Desktop (no terminal):**
1. Install GitHub Desktop → **File → New Repository**, point it at the folder
2. **Publish repository** to GitHub
3. In Netlify: **Site configuration → Build & deploy → Link to a Git repository**
4. Build command: *blank*. Publish directory: `.`
5. Now every commit auto-deploys

**Terminal, if you prefer:**
```bash
cd ml-snowmelt
git init && git add . && git commit -m "Initial site"
git branch -M main
git remote add origin https://github.com/USERNAME/ml-snowmelt.git
git push -u origin main
```

**Netlify CLI, for one-command deploys:**
```bash
npm install -g netlify-cli
netlify login
netlify deploy --prod --dir .
```

## Editing the site

Everything is in `index.html`. Useful landmarks when you open it:

- **Brand colors** — the `:root` block at the top (`--spruce`, `--brass`, `--bone`)
- **Spec table** — search for `class="rows"` in the Standard tab
- **Calculator assumptions** — near the bottom in the script: `W_PER_SQFT`,
  `BTU_PER_SQFT`, `BOILER_EFF`, `PUMP_KW`
- **Partnership %** — search for `TBD` to set the negotiated number
- **Contact info** — search for `woodalljosh128` (appears in the footer and JSON-LD)

Save the file, re-deploy, done.

## Regenerating the preview image

`og-image.png` was rendered with substitute fonts. To make it pixel-perfect in
Fraunces, rebuild it in any design tool at **1200×630** using the brand colors:
spruce `#20302b`, brass `#b08a3e`, brass light `#c9a75a`, bone `#f4efe4`.
Keep the filename `og-image.png` and the meta tags keep working.
