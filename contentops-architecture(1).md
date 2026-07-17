# ContentOps — Internal Content Production System
**Architecture & Schema v1**
*Working name — rename to taste (Forge, Mountain Content Engine, etc.)*

---

## 1. What this actually is

TextBroker is a two-sided marketplace: clients post orders, a writer pool claims them, money flows through escrow, the platform skims margin. You don't need 60% of that. You're a single shop producing your own marketing content.

So the design strips out the marketplace/escrow half and keeps the **production engine**: a brief queue, a contributor pool (you, freelancers, or AI), a review/QC state machine, and — the part TextBroker doesn't have — **asset sequencing** tied to your builds.

The model is built around your reality, not a generic CMS:

- Content is tied to a **Property/Lot** (Lot 14, Lot 20) and/or a **Campaign**.
- One **brief** spawns multiple **channel deliverables** (LinkedIn carousel, IG reel script, blog post, email) instead of one flat "order."
- **Contributors** have a type — `self`, `freelance`, or `ai` — so an AI-drafted piece and a human-written one run through the same review gate.
- **Assets** carry EXIF/filename metadata and a sequence index, so the chronological framing→staged ordering you do by hand becomes a stored, reusable property of the asset.

---

## 2. Tech stack

| Layer | Choice | Why |
|---|---|---|
| Language | Python 3.11+ | Matches your existing stacks |
| Web framework | Flask + Blueprints | Lightweight, you've shipped this before |
| ORM | SQLAlchemy 2.x | Same as your prior Flask/SQLite builds |
| DB (dev) | SQLite | Zero-config, runs in iSH |
| DB (prod) | PostgreSQL | Swap via connection string; nothing else changes |
| Auth | JWT (single user / small team) | You've built JWT-secured APIs already |
| Scheduler | APScheduler | Scheduled publishing + due-date reminders |
| AI drafts | Anthropic API | First-draft generation for `ai` contributors |
| Frontend | Jinja server-render **or** thin SPA | Mobile-first; see §7 |
| Deploy | One-command VPS script | Reuse your existing deploy pattern |

Design rule: **the DB schema is the contract.** Frontend and AI hooks are swappable; the schema below is the thing to get right first.

---

## 3. Domain model (entities)

```
Property ──< Campaign ──< ContentPiece ──< Deliverable
   │                          │                 │
   └──< Asset >──┐            │                 └──< Review
                 └── ContentAsset ──┘            └──< Revision
Contributor ──< ContentPiece (assigned)
Tag >── ContentTag ── ContentPiece
```

- **Property** — a lot/listing. The gravitational center; most content hangs off one.
- **Campaign** — a launch or theme grouping pieces toward an objective (e.g. "Lot 14 Launch").
- **ContentPiece** — the master brief. The "order." Holds the brief, target keyword, tier, assignment, and status.
- **Deliverable** — a channel-specific output of a piece. One piece → many deliverables.
- **Contributor** — who produces it: `self` / `freelance` / `ai`.
- **Asset** — a media file with EXIF/sequence metadata.
- **ContentAsset** — M:N link between assets and pieces/deliverables, with position.
- **Review** — a QC pass on a deliverable: rating, checklist, originality score, decision.
- **Revision** — a versioned snapshot of a deliverable's body.
- **Tag / ContentTag** — flexible categorization (keyword cluster, content type, funnel stage).

---

## 4. Database schema

SQLAlchemy-style. Types shown generically; `JSON` = JSONB in Postgres, TEXT-JSON in SQLite.

### properties
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| name | str | "Lot 14" |
| address | str | |
| list_price | int | dollars |
| status | enum | `pipeline` / `active` / `under_contract` / `sold` |
| brand | str | "Mountain Luxury by DH" |
| listing_brokerage | str | "Coldwell Banker" |
| notes | text | |
| created_at | datetime | |

### campaigns
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| name | str | |
| property_id | FK→properties | nullable (brand-level campaigns) |
| objective | str | "Drive showings for Lot 14" |
| start_date / end_date | date | |
| status | enum | `planned` / `active` / `done` |

### contributors
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| name | str | |
| type | enum | `self` / `freelance` / `ai` |
| tier | enum | `2`–`5` (quality band; mirrors TextBroker tiers) |
| rate | numeric | per-word or per-piece; 0 for `self`/`ai` |
| ai_model | str | nullable; e.g. `claude-opus-4-8` when type=`ai` |
| email | str | nullable |
| specialties | JSON | ["luxury", "SEO", "video script"] |
| active | bool | |

### content_pieces  *(the brief / "order")*
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| title | str | |
| campaign_id | FK→campaigns | nullable |
| property_id | FK→properties | nullable |
| content_type | enum | `blog` / `social` / `email` / `landing` / `script` / `carousel` |
| brief | text | the spec the contributor works from |
| target_keyword | str | nullable |
| keyword_cluster | JSON | nullable |
| tier | enum | required quality band `2`–`5` |
| assigned_contributor_id | FK→contributors | nullable until assigned |
| status | enum | see §5 state machine |
| priority | enum | `low` / `normal` / `high` |
| due_date | date | nullable |
| cost | numeric | rolled up from contributor rate / token cost |
| created_at / updated_at | datetime | |

### deliverables  *(channel-specific output)*
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| content_piece_id | FK→content_pieces | |
| channel | enum | `linkedin` / `instagram` / `tiktok` / `youtube` / `email` / `web` |
| format | str | "carousel", "reel script", "long-form post" |
| body | text | the actual content |
| status | enum | mirrors piece states, per-channel |
| scheduled_at | datetime | nullable |
| published_at | datetime | nullable |
| published_url | str | nullable |
| performance | JSON | impressions, clicks, leads — backfilled |

### assets  *(your EXIF sequencing lives here)*
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| property_id | FK→properties | nullable |
| filename | str | original iPhone filename |
| storage_path | str | local path or S3/URL |
| asset_type | enum | `photo` / `video` / `floorplan` / `logo` |
| exif_datetime | datetime | parsed from EXIF — drives ordering |
| sequence_index | int | computed chronological position |
| phase | enum | nullable: `framing` / `rough` / `finish` / `staged` |
| caption | text | nullable |
| created_at | datetime | |

### content_assets  *(M:N link, ordered)*
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| asset_id | FK→assets | |
| content_piece_id | FK→content_pieces | nullable |
| deliverable_id | FK→deliverables | nullable |
| position | int | slide/sequence order within the piece |

### revisions
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| deliverable_id | FK→deliverables | |
| version | int | |
| body_snapshot | text | |
| editor_id | FK→contributors | |
| notes | text | |
| created_at | datetime | |

### reviews  *(QC gate)*
| Column | Type | Notes |
|---|---|---|
| id | PK | |
| deliverable_id | FK→deliverables | |
| reviewer_id | FK→contributors | |
| rating | int | 1–5 |
| checklist | JSON | {brand_voice: true, cta_present: true, ...} |
| originality_score | numeric | nullable; from plagiarism/AI-detection pass |
| decision | enum | `approve` / `revise` / `reject` |
| notes | text | |
| created_at | datetime | |

### tags / content_tags
`tags(id, name, kind)` where kind ∈ `cluster` / `funnel_stage` / `theme`; `content_tags(content_piece_id, tag_id)`.

---

## 5. Workflow state machine

The core of the system. A `ContentPiece` (and each `Deliverable`) moves through validated transitions — you never let a piece jump from `draft` to `published`.

```mermaid
stateDiagram-v2
    [*] --> draft_brief
    draft_brief --> ready: brief complete
    ready --> assigned: contributor set
    assigned --> in_progress: work started
    in_progress --> submitted: draft done
    submitted --> in_review: QC picks up
    in_review --> revisions: decision=revise
    in_review --> approved: decision=approve
    in_review --> rejected: decision=reject
    revisions --> in_progress: rework
    approved --> scheduled: date set
    scheduled --> published: APScheduler fires
    published --> archived
    rejected --> archived
```

Enforce transitions in one place:

```python
ALLOWED = {
    "draft_brief": {"ready"},
    "ready": {"assigned"},
    "assigned": {"in_progress"},
    "in_progress": {"submitted"},
    "submitted": {"in_review"},
    "in_review": {"revisions", "approved", "rejected"},
    "revisions": {"in_progress"},
    "approved": {"scheduled"},
    "scheduled": {"published"},
    "published": {"archived"},
    "rejected": {"archived"},
}

def transition(piece, new_status, actor):
    if new_status not in ALLOWED.get(piece.status, set()):
        raise InvalidTransition(piece.status, new_status)
    piece.status = new_status
    log_event(piece, new_status, actor)
```

**AI contributors slot into the same machine.** A piece assigned to an `ai` contributor auto-generates a draft at `assigned → in_progress → submitted` via the Anthropic API, then still hits `in_review` like any human draft. QC is never skipped just because a bot wrote it.

---

## 6. API surface (REST)

JWT-protected. Resource-oriented.

```
Auth
  POST   /auth/login                 → token

Properties / Campaigns
  GET    /properties
  POST   /properties
  GET    /campaigns?property_id=

Pieces (briefs)
  GET    /pieces?status=&property_id=&assigned=
  POST   /pieces                     create brief
  GET    /pieces/{id}
  PATCH  /pieces/{id}
  POST   /pieces/{id}/assign         {contributor_id}
  POST   /pieces/{id}/transition     {to: "in_review"}
  POST   /pieces/{id}/generate       AI draft (ai contributors)

Deliverables
  GET    /pieces/{id}/deliverables
  POST   /pieces/{id}/deliverables   {channel, format}
  PATCH  /deliverables/{id}
  POST   /deliverables/{id}/schedule {scheduled_at}

Assets
  GET    /properties/{id}/assets?ordered=true
  POST   /assets                     upload + EXIF parse
  POST   /assets/sequence            recompute order for a property

Review
  POST   /deliverables/{id}/reviews  {rating, decision, checklist}

Calendar
  GET    /calendar?from=&to=         scheduled + published items
```

`/assets/sequence` is the codified version of your manual workflow: read EXIF datetime, fall back to filename parsing, sort, write `sequence_index`. Then a carousel deliverable just pulls `?ordered=true`.

---

## 7. Frontend options

You work from your iPhone, so mobile-first is non-negotiable.

- **Option A — Jinja server-render.** Fastest to ship, no build step, runs anywhere. Best if you want this live this week.
- **Option B — Thin SPA (React/Svelte) on the REST API.** Better drag-to-reorder for carousels and a slicker calendar, but adds a build pipeline.

Recommendation: **start with A.** The API is identical either way, so a later SPA swap costs you nothing on the backend. Three core screens — Pipeline board (kanban by status), Piece detail (brief + deliverables + assets), Calendar.

---

## 8. AI draft hook

For `ai` contributors, `/pieces/{id}/generate` builds a prompt from the brief + property context + brand voice and calls the API. Output lands as a `Deliverable` in `submitted` — never auto-approved.

```python
def generate_draft(piece, deliverable):
    prompt = build_prompt(
        brief=piece.brief,
        property=piece.property,          # Lot 14 facts
        channel=deliverable.channel,
        brand_voice=BRAND_VOICE,          # spruce/brass/bone, Fraunces/Inter spine
        keyword=piece.target_keyword,
    )
    body = anthropic_complete(prompt, model=piece.contributor.ai_model)
    deliverable.body = body
    transition(piece, "submitted", actor=piece.contributor)
```

Token cost writes back to `content_pieces.cost` so you can see per-piece economics — same cost-discipline instinct you applied to the prospect pipeline.

---

## 9. Build order

1. **Schema + migrations** — get the 11 tables and enums right. Everything hangs off this.
2. **Pieces + transition engine** — the state machine with validation and event logging.
3. **Deliverables + assets** — channel outputs and the EXIF sequencer.
4. **Review gate** — QC checklist + decision routing back to `revisions`.
5. **Calendar + APScheduler** — scheduled publishing and due-date nudges.
6. **AI hook** — draft generation for `ai` contributors.
7. **Frontend** — Jinja kanban + detail + calendar.
8. **Deploy script** — VPS one-command, Postgres swap.

---

## 10. What I deliberately left out (vs TextBroker)

- **Escrow / payments / payout ledger** — you're not paying a writer pool through the app. If you later use freelancers, `contributors.rate` + `content_pieces.cost` already track spend; you'd add an invoices table, not escrow.
- **Public writer marketplace / bidding** — single-shop tool, no order claiming.
- **Multi-client tenancy** — one tenant (you). If you ever productize this for other builders, add an `org_id` to every table and you're most of the way there.
