# CASVU Agent — Developer Guide

> Everything a developer needs to understand, run, and extend this project.

---

## Table of Contents

1. [System Overview](#system-overview)
2. [Pipeline Flow](#pipeline-flow)
3. [Frontend Architecture](#frontend-architecture)
4. [Backend Architecture](#backend-architecture)
5. [The VoiceCard System](#the-voicecard-system)
6. [Content Generation](#content-generation)
7. [Engagement Prediction (ML)](#engagement-prediction-ml)
8. [Spymaster — Competitive Arbitrage](#spymaster--competitive-arbitrage)
9. [Image Generation](#image-generation)
10. [Automation Worker](#automation-worker)
11. [API Reference](#api-reference)
12. [Environment & Configuration](#environment--configuration)
13. [Dev Workflow](#dev-workflow)

---

## System Overview

CASVU Agent is a monorepo with a **React + Vite** frontend and a **FastAPI** backend. The user pastes a URL, and the system autonomously researches the brand, builds a voice profile, generates multi-channel marketing content, scores it with an ML model, and optionally generates brand-aligned images.

```
┌──────────────┐     /api proxy      ┌──────────────────┐
│  React SPA   │ ──────────────────► │  FastAPI Server  │
│  :5173       │ ◄────────────────── │  :8001           │
└──────────────┘                     └────────┬─────────┘
                                              │
                          ┌───────────────────┼───────────────────┐
                          │                   │                   │
                    ┌─────▼─────┐     ┌───────▼──────┐   ┌───────▼──────┐
                    │  SerpAPI  │     │  Gemini API  │   │  OpenAI API  │
                    │  (scrape) │     │  (generate)  │   │  (build/     │
                    └───────────┘     │  (images)    │   │   filter)    │
                                      └──────────────┘   └──────────────┘
```

**Key design decision**: The frontend never calls external APIs directly. All AI/ML work happens server-side through the `/api/*` endpoints. Vite's dev server proxies `/api` requests to `localhost:8001` (configured in `vite.config.ts`).

---

## Pipeline Flow

When a user submits a URL, the following stages execute sequentially in `backend/index.py`:

```
URL Input
    │
    ▼
┌─────────────────────────────────────────────┐
│ STAGE 1: RESEARCH                           │
│                                             │
│  scraper.py                                 │
│  ├── Direct homepage crawl + subpages       │
│  ├── 4 SerpAPI search passes:               │
│  │   ├── brand_core (about/mission/values)  │
│  │   ├── blog_content (articles/posts)      │
│  │   ├── social_content (LinkedIn/Twitter)  │
│  │   └── press_editorial (interviews)       │
│  └── GPT-4o-mini filters each page for      │
│      brand signal relevance                 │
│                                             │
│  Output: ScrapeResult                       │
│    ├── brand_text (≤14,000 chars)           │
│    ├── past_posts (≤4,000 chars)            │
│    └── sources list                         │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│ STAGE 2: BUILD VOICE CARD                   │
│                                             │
│  builder.py                                 │
│  ├── Sends brand_text + past_posts to GPT-4o│
│  ├── Structured JSON extraction with        │
│  │   few-shot example (Lumio brand)         │
│  ├── Auto-retries on parse failure (2x)     │
│  └── Validates against Pydantic schema      │
│                                             │
│  Output: VoiceCard                          │
│    ├── brand_name, industry, value_props    │
│    ├── tone (6 axes, 0.0–1.0 each)         │
│    ├── personas (with awareness levels)     │
│    ├── vocabulary (never/prefer/avoid)      │
│    ├── visual profile (colors, imagery)     │
│    ├── CTA variants                         │
│    └── generation recipes per channel       │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│ STAGE 3: GENERATE CONTENT                   │
│                                             │
│  generator.py (Gemini 2.5 Flash)            │
│  ├── LinkedIn post                          │
│  ├── Instagram caption                      │
│  └── Website copy (hero, about, features,   │
│      CTA, meta title/description)           │
│                                             │
│  Each generation uses:                      │
│    ├── GEO-SEO Master Prompt rules          │
│    ├── VoiceCard.build_prompt() output      │
│    ├── Brand Kit overrides (if saved)       │
│    └── Dynamic strategy based on industry   │
└─────────────────┬───────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────┐
│ STAGE 4: SCORE ENGAGEMENT                   │
│                                             │
│  predictor.py (LightGBM)                    │
│  ├── Extracts 22 NLP features               │
│  ├── Predicts tier: low / medium / high     │
│  ├── Returns probability distribution       │
│  └── Generates actionable advice            │
└─────────────────────────────────────────────┘
```

---

## Frontend Architecture

**Stack**: React 18, TypeScript, Vite 5, Tailwind CSS 3.4, Framer Motion 10, Lucide Icons

### App Flow (`App.tsx`)

The app has two views controlled by a `useState` hook:

1. **Landing Page** (`view === 'landing'`) — Renders `Index`, `AboutSection`, `FeaturedVideoSection`, `PhilosophySection`, `ServicesSection`
2. **Dashboard** (`view === 'dashboard'`) — Renders `Dashboard` with the target URL

Transition happens when the user submits a URL → opens `AuthModal` (simulated, no real auth) → calls `onAuthSuccess(url)` → switches to dashboard view.

### Component Breakdown

| Component | Purpose |
|-----------|---------|
| `Index.tsx` | Landing hero with URL input form and looping background video |
| `AuthModal.tsx` | Simulated sign-up gate (Email/Google/GitHub buttons all just set a 1.5s timeout) |
| `Dashboard.tsx` | Main workspace — fires `POST /api/generate` on mount, renders 5 tabs |
| `LoadingWorkspace.tsx` | Animated pipeline progress with 6 timed steps while waiting for the backend |
| `SpymasterTab.tsx` | Competitor arbitrage UI — 3 URL inputs → `POST /api/spymaster` |
| `BrandKit.tsx` | Brand guidelines editor — loads from / saves to `POST /api/brand-assets` |
| `Automations.tsx` | Site watchlist manager + history viewer |

### Dashboard Tabs

```
sidebar tabs:
  ├── Social Transcreation   → LinkedIn + Instagram cards with copy, hashtags, engagement score, image gen
  ├── GEO Website Copy       → Hero, About, Features, CTA, Meta sections
  ├── Competitor Arbitrage    → SpymasterTab component
  ├── Daily Automation        → Automations component
  └── Brand Kit               → BrandKit component
```

### Design System

The custom **"Liquid Glass"** effect is defined in `src/index.css`:
- Uses `backdrop-filter: blur(4px)` with a luminosity blend mode
- A `::before` pseudo-element creates a gradient border that simulates glass refraction
- Applied via the `.liquid-glass` utility class throughout the UI

Font: **Instrument Serif** (Google Fonts) for display headings. Tailwind defaults for body text.

---

## Backend Architecture

**Stack**: FastAPI, Uvicorn, Python 3.10+

### Entry Point: `backend/index.py`

This is the main server (470 lines). It defines all API routes and orchestrates the pipeline. **Do not confuse with `main.py`**, which is a legacy simplified version with hardcoded mock data.

### Directory Map

```
backend/
├── index.py                  # Main API server — START HERE
├── main.py                   # Legacy/simplified server (not used in production)
├── automation_worker.py      # Background 24h content scheduler
├── image_generator.py        # Imagen 4.0 via google-genai SDK
├── context.json              # Default SEO keywords & engagement strategy
├── brand_assets.json          # Created at runtime when Brand Kit is saved
│
├── voice_card/               # Brand DNA extraction subsystem
│   ├── __init__.py           # Exports VoiceCard, Channel
│   ├── voice_card.py         # Pydantic schema (870 lines, ~35KB) — THE CORE DATA MODEL
│   ├── scraper.py            # Multi-pass SerpAPI agent (Stage 1)
│   └── builder.py            # GPT-4o → VoiceCard builder (Stage 2)
│
├── core/                     # AI orchestration
│   ├── generator.py          # Content generation engine (Stage 3)
│   └── spymaster.py          # Competitive arbitrage pipeline
│
├── engagement_model/         # ML prediction subsystem
│   ├── predictor.py          # Inference: load model, extract features, predict
│   ├── features/
│   │   └── extractor.py      # 22 structural NLP feature functions
│   ├── model/
│   │   └── engagement_model.pkl   # Trained sklearn Pipeline (StandardScaler + LGBMClassifier)
│   └── training/
│       └── train.py          # Training script
│
├── content_engine/           # Extended pipeline (Scout → Ear → Brain → Strategist)
│   ├── scout/                # Search query generation
│   ├── ear/                  # News harvesting via Exa API
│   ├── brain/                # Relevance analysis
│   └── strategist/           # Engagement strategy formulation
│
└── mock_brands/              # Test fixtures: bakery.json, fashion.json, saas.json
```

### Key Design Patterns

1. **Dynamic Strategy Selection** (`index.py:148–160`): The backend detects whether the target brand is tech/AI-related. Non-tech brands get organic strategy; tech brands get AI-specific context from `context.json`.

2. **Brand Kit Injection** (`index.py:162–199`): If the user has saved brand guidelines via the Brand Kit editor, those are loaded from `brand_assets.json` and appended to the generation task prompt.

3. **Sanitization** (`index.py:57–73`): All LLM outputs are sanitized — hashtags are normalized from strings to arrays, empty values are cleaned.

4. **Graceful Degradation**: The engagement model loads inside a try/except. If LightGBM or the model file is missing, the system continues without predictions rather than crashing.

---

## The VoiceCard System

The VoiceCard (`voice_card/voice_card.py`, 870 lines) is the central data model. It's a Pydantic schema that captures everything about a brand's communication style.

### Core Components

| Component | What It Contains |
|-----------|-----------------|
| `ToneProfile` | 6 axes (formal↔casual, serious↔playful, etc.) each scored 0.0–1.0, with per-channel overrides and conflict resolution rules |
| `Persona` | Target reader profiles with awareness level (Eugene Schwartz model), sophistication (1–5), pain points, objections, triggers |
| `Vocabulary` | Term rules (never/prefer/avoid), semantic off-limits, hard validation + LLM-based semantic validation |
| `StyleMechanics` | Sentence length, bullet policy, em-dash/ellipsis rules, word count targets per channel |
| `CTAProfile` | CTA variants with intensity levels (soft/medium/hard), awareness-gated ceiling system |
| `VisualProfile` | Colors, imagery style, avoidance rules — feeds into image generation prompts |
| `GenerationRecipe` | Per-channel output schema (hook/body/cta structure), intent, funnel stage |
| `FieldConfidence` | Tracks how confident the extraction was for each field, with source weighting |

### How `build_prompt()` Works

When generating content, `VoiceCard.build_prompt()` assembles the full system prompt:

1. Sets brand identity context
2. Retrieves diverse content examples ranked by relevance
3. Resolves tone for the specific channel + persona combination
4. Checks confidence level to decide injection mode (`instruct` / `suggest` / `examples_only`)
5. Adds persona instructions (filtered by content intent)
6. Adds style mechanics and vocabulary rules
7. Selects the appropriate CTA variant (awareness-gated)
8. Appends the task and expected JSON output schema

### Confidence-Based Prompt Injection

The system adjusts how forcefully it applies extracted rules based on evidence quality:

| Effective Score | Mode | Behavior |
|----------------|------|----------|
| ≥ 0.72 | `instruct` | Direct instructions ("Write formally. No slang.") |
| 0.45–0.72 | `suggest` | Softened language ("Lean slightly formal") |
| < 0.45 | `examples_only` | Rely on examples, skip explicit rules |

Effective score = raw score × source weight (manual_override: 1.0, brand_document: 0.9, past_posts: 0.75, web_research: 0.5, default: 0.2).

---

## Content Generation

### Generator (`core/generator.py`)

Supports three LLM providers:

| Provider | Model | Used For |
|----------|-------|----------|
| `gemini` (default) | `gemini-2.5-flash` | Primary content generation |
| `openai` | `gpt-4o` | Fallback / alternative |
| `vertex` | `gemini-1.5-pro-001` | Google Cloud integration |

The generator:
1. Calls `VoiceCard.build_prompt()` to build the system prompt
2. Loads the GEO-SEO Master Prompt from `docs/hackathon/phase1_master_prompt.md` (if it exists)
3. Sends to the LLM with structured JSON output format
4. Parses the response, stripping any markdown fences

### Channels Generated

| Channel | Output Fields | Model |
|---------|--------------|-------|
| LinkedIn | hook, body, cta, hashtags, citability_score | Gemini 2.5 Flash |
| Instagram | caption, hashtags, citability_score | Gemini 2.5 Flash |
| Landing Page | hero_headline, hero_subheadline, about_section, features[], cta_text, meta_title, meta_description | Gemini 2.5 Flash |

---

## Engagement Prediction (ML)

### Pipeline

```
Raw Post Text
    │
    ▼
extractor.py (22 features)
    │
    ▼
StandardScaler → LGBMClassifier
    │
    ▼
Tier: low / medium / high
+ Probability distribution
+ Actionable advice string
```

### Feature Categories (22 total)

- **Structure**: post_length, line_count, paragraph_count, whitespace_ratio
- **Hook Quality**: has_hook (first line ends with ? or !), first_line_length, has_storytelling_opener
- **Readability**: sentence_count, avg_sentence_length, flesch_reading_ease, flesch_kincaid_grade
- **Formatting**: capitalisation_ratio, emoji_count, emoji_density, hashtag_count, mention_count, url_count
- **Content Signals**: bullet_point_count, has_list, has_call_to_action, contains_numbers, number_density

### Tier Thresholds

Percentile-based on the training data:
- **Low**: bottom 33rd percentile
- **Medium**: 33rd–66th percentile
- **High**: top 33rd percentile

Weighted score formula: `likes × 1 + comments × 3 + reposts × 2`

### Retraining

```bash
cd backend/engagement_model

# 1. Place raw data in data/raw/linkedin_posts.csv
#    Required columns: post_text, likes, comments, reposts_counter

# 2. Extract features
python features/extractor.py

# 3. Train model
python training/train.py
# Saves to model/engagement_model.pkl
```

---

## Spymaster — Competitive Arbitrage

`core/spymaster.py` implements a 4-step autonomous pipeline:

### Step 1: Harvest
For each competitor URL (max 3), runs the same `scrape_brand()` function used in the main pipeline. Splits all scraped text into ~150-word chunks.

### Step 2: Rank
Every chunk is scored by the LightGBM engagement predictor. Chunks are sorted by `high_probability` descending. The top chunk becomes the "winning" competitor content.

### Step 3: Extract Brief
The top chunk is sent to **GPT-4o** (not Gemini) with a structured extraction prompt. Returns:
- `core_topic`: Main theme in 5–10 words
- `emotional_angle`: Primary emotion/pain point targeted
- `hook_strategy`: How the opening grabs attention
- `key_phrases`: 3–5 defining keywords
- `why_it_works`: Structural + psychological explanation

### Step 4: Counter-Program
Generates a counter-post using the brand's own VoiceCard + the competitive brief as context. The generator receives explicit instructions to "out-position, not copy." The counter-post is then scored by the engagement predictor.

---

## Image Generation

`backend/image_generator.py` uses **Imagen 4.0** (`imagen-4.0-generate-001`) via the `google-genai` SDK.

The prompt is automatically enhanced with:
- Brand name and industry context
- Visual profile from the VoiceCard (colors, imagery style, avoidance rules)
- "No text overlays. Photorealistic quality." constraint

Supports aspect ratios: `1:1`, `16:9`, `9:16`, `4:3`, `3:4`

Returns base64-encoded PNG. The frontend renders it inline and offers a download button.

---

## Automation Worker

`backend/automation_worker.py` is a standalone background process (not integrated into the FastAPI server).

```bash
python automation_worker.py           # Infinite loop, runs every 24h
python automation_worker.py --test    # Single pass
python automation_worker.py --url X   # Process one URL
```

It reads `monitored_sites.json`, runs the full pipeline for each URL, and saves results as timestamped JSON files in `backend/history/`. The dashboard's "Daily Automation" tab reads these via `/api/history`.

---

## API Reference

| Method | Endpoint | Request Body | Response |
|--------|----------|-------------|----------|
| `GET` | `/api/health` | — | `{"status": "ok"}` |
| `POST` | `/api/generate` | `{"url": "..."}` | Full pipeline result (brand, content, engagement) |
| `POST` | `/api/generate-image` | `{"brand_name", "industry", "visual_prompt", "aspect_ratio"}` | `{"image_base64", "mime_type", "caption"}` |
| `POST` | `/api/spymaster` | `{"competitor_urls": [...], "sme_url": "..."}` | Competitive brief + counter-post |
| `GET` | `/api/brand-assets` | — | Saved brand kit JSON |
| `POST` | `/api/brand-assets` | Brand kit object | `{"status": "ok"}` |
| `GET` | `/api/monitoring` | — | List of monitored URLs |
| `POST` | `/api/monitoring/add` | `{"url": "..."}` | Updated list |
| `POST` | `/api/monitoring/remove` | `{"url": "..."}` | Updated list |
| `GET` | `/api/history` | — | List of history filenames |
| `GET` | `/api/history/{filename}` | — | Full archived run JSON |

---

## Environment & Configuration

### Required API Keys (`.env` in project root)

| Key | Used By | Required |
|-----|---------|----------|
| `OPENAI_API_KEY` | `builder.py` (VoiceCard extraction), `scraper.py` (page filter), `spymaster.py` (brief extraction) | Yes |
| `GEMINI_API_KEY` | `generator.py` (content), `image_generator.py` (visuals) | Yes |
| `SERPAPI_KEY` | `scraper.py` (web research) | Yes |
| `EXA_API_KEY` | `content_engine/ear/` (news harvesting) | Optional |

### Runtime Files (auto-created, gitignored)

| File | Purpose |
|------|---------|
| `backend/brand_assets.json` | Persisted Brand Kit data |
| `backend/monitored_sites.json` | Watchlist URLs |
| `backend/history/*.json` | Archived automation runs |

---

## Dev Workflow

### First-Time Setup

```bash
# Frontend
npm install

# Backend
cd backend
pip install -r requirements.txt
brew install libomp  # macOS only, for LightGBM

# Environment
cp .env.example .env  # Then fill in your API keys
```

### Running Locally

```bash
# Terminal 1: Backend
cd backend && python index.py        # http://localhost:8001

# Terminal 2: Frontend
npm run dev                           # http://localhost:5173
```

### Important Notes for New Developers

1. **`index.py` is the real backend**, not `main.py`. The `main.py` file uses hardcoded mock data and an older import path.

2. **The VoiceCard schema is strict**. If you modify `voice_card.py`, the builder may start failing because GPT-4o's JSON output no longer validates. Always run the builder test after schema changes.

3. **Auth is simulated**. `AuthModal.tsx` has no real auth backend — all buttons trigger a 1.5s `setTimeout` then proceed. This is a demo/hackathon pattern.

4. **The engagement model ships pre-trained** (`engagement_model.pkl`, ~5MB). You don't need training data to run the app. Only retrain if you have new LinkedIn post data.

5. **The Vite proxy is critical**. The frontend calls `/api/generate` (relative), and Vite rewrites this to `http://127.0.0.1:8001/api/generate`. Without the backend running, all API calls will 404.

6. **CORS is wide open** (`allow_origins=["*"]`). This is fine for local dev but must be locked down for production.

---

*Last updated: April 2026*
