# grok-x

**Real-time X Intelligence for Claude Code**

Search, monitor, analyze, and extract structured intelligence from X (Twitter) using Grok's native `x_search` tool — directly inside Claude Code. No browser required. No scraping. Real-time access to the full X firehose via the xAI Responses API.

---

## What it does

`/grok-x` brings four distinct capabilities to Claude Code:

**X Search** — Grok's native `x_search` tool queries the live X platform. Monitor specific accounts, filter by date range, and analyze embedded images and videos in posts. This is not keyword scraping — it is semantic search against real-time X content.

**Cross-platform research** — Add `--web` to run `web_search` alongside `x_search`. Verify claims, find corroborating sources, and get a full picture across X and the open web in a single query.

**Data analysis** — Add `--analyze` to activate `code_interpreter`. Grok writes and executes code to compute engagement statistics, posting frequency, trend velocity, and other quantitative signals from search results.

**Structured extraction** — Add `--extract SCHEMA` to get typed JSON output. Five built-in schemas cover sentiment scoring, narrative mapping, timeline construction, account profiling, and claim attribution. Useful for piping results into downstream systems.

---

## Prerequisites

- [Claude Code](https://claude.ai/code) installed and authenticated
- Python 3.9 or later
- An xAI API key (see [Getting an xAI API key](#getting-an-xai-api-key) below)

---

## Installation

**One-liner:**

```bash
bash <(curl -fsSL https://raw.githubusercontent.com/stat-guy/grok-x/main/install.sh)
```

The installer creates a virtual environment at `~/.claude/skills/grok-x/.venv`, installs dependencies, and registers the skill.

**Manual installation:**

```bash
# 1. Clone the skill
git clone https://github.com/stat-guy/grok-x.git ~/.claude/skills/grok-x

# 2. Create a virtual environment
python3 -m venv ~/.claude/skills/grok-x/.venv

# 3. Install dependencies
~/.claude/skills/grok-x/.venv/bin/pip install openai

# 4. Verify
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py --help
```

---

## Configuration

Add your xAI API key to `~/.claude/settings.json`:

```json
{
  "env": {
    "XAI_API_KEY": "xai-your-key-here",
    "GROK_X_DEFAULT_MODEL": "grok-4-1-fast-reasoning"
  }
}
```

`GROK_X_DEFAULT_MODEL` is optional. If omitted, the skill defaults to `grok-4-1-fast-reasoning`. You can override the model per-query using `--fast` or `--deep` flags regardless of this setting.

---

## Getting an xAI API key

1. Go to [console.x.ai](https://console.x.ai)
2. Sign in with your X account
3. Navigate to **API Keys** in the left sidebar
4. Click **Create key**
5. Copy the key and add it to `~/.claude/settings.json` as shown above

xAI API keys begin with `xai-`.

---

## Usage

Invoke the skill from within a Claude Code session:

```
/grok-x <query or analysis request>
```

Claude Code runs the underlying Python script:

```
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "<query>" [flags]
```

### Tool combinations

| Mode | Tools activated | Best for |
|------|----------------|----------|
| Default | `x_search` | General X research |
| `--web` | `x_search` + `web_search` | Cross-platform verification |
| `--analyze` | `x_search` + `code_interpreter` | Trend stats, frequency analysis, engagement |
| `--extract SCHEMA` | `x_search` + structured output | Typed JSON extraction |
| `--images` | Adds `enable_image_understanding` | Charts, screenshots, memes in posts |
| `--videos` | Adds `enable_video_understanding` | Videos in posts (X Search exclusive) |

### Model selection

| Flag | Model | Use when |
|------|-------|----------|
| (none) | `grok-4-1-fast-reasoning` | Default — complex analysis |
| `--fast` | `grok-4-1-fast-non-reasoning` | Quick lookups, simple searches |
| `--deep` | `grok-4-0709` | Maximum depth, higher cost |
| `--extract` | `grok-4-1-fast-non-reasoning` | Auto-selected — required for structured output with tools |

### X Search flags

| Flag | Description | Limit |
|------|-------------|-------|
| `--handles h1,h2` | Focus on specific accounts (@ optional) | Max 10 |
| `--exclude h1,h2` | Exclude accounts (cannot combine with `--handles`) | Max 10 |
| `--from YYYY-MM-DD` | Start of date range | — |
| `--to YYYY-MM-DD` | End of date range | — |
| `--images` / `-i` | Analyse images in posts | — |
| `--videos` / `-v` | Analyse videos in posts | — |

### Tool flags

| Flag | Adds |
|------|------|
| `--web` / `-w` | `web_search` alongside `x_search` |
| `--analyze` / `-a` | `code_interpreter` for data analysis |
| `--extract SCHEMA` | Structured JSON output |

### Output flags

| Flag | Effect |
|------|--------|
| `--citations` / `-c` | Print all citation URLs after response |
| `--no-stream` | Disable streaming |

### Structured extract schemas

| Schema | Returns |
|--------|---------|
| `sentiment` | `overall_sentiment`, `sentiment_score` (-1 to 1), `key_claims[]`, `notable_accounts[]` |
| `narrative` | `dominant_narratives[]`, `emerging_narratives[]`, `counter_narratives[]` |
| `timeline` | `events[]` with `date`, `source_handle`, `significance`, `url` |
| `profiles` | Per-handle: `posting_style`, `main_topics[]`, `key_positions[]`, `recent_notable_posts[]` |
| `claims` | `claims[]` with `attribution`, `claim_type`, `verifiable` flag, `context`, `url` |

---

## Example outputs

### Handle monitoring with video analysis

```
/grok-x "What has @atrupar posted about this week?" --handles atrupar --videos --from 2026-02-25
```

**Output:**

> **@atrupar — Weekly Summary (Feb 25 – Mar 4, 2026)**
>
> Aaron Rupar posted 34 times this week, with a sharp focus on Congressional hearings and White House press briefings. Video content accounted for 22 of 34 posts.
>
> **Notable posts:**
>
> > "Watching the press secretary explain why the administration doesn't consider this a constitutional crisis is genuinely surreal."
> > — *Feb 26, 2026* · 41K likes · 18K reposts
>
> Video frame analysis: 47-second clip from the White House briefing room. Speaker at the podium, four reporters visible with raised hands. Chyron at bottom reads "LIVE: White House Press Briefing." No visual aids or slides present.
>
> > "This exchange between Sen. Warren and the Treasury Secretary is the most direct questioning I've seen in months."
> > — *Feb 28, 2026* · 67K likes · 29K reposts
>
> Video frame analysis: Senate hearing chamber. Two individuals visible — one at the witness table, one at the dais. Caption overlay from C-SPAN feed. Timestamp shows 2h 14m into the hearing. Body language of the witness shows visible tension.
>
> > "They keep using the word 'reform' but nobody is defining what they're reforming toward."
> > — *Mar 1, 2026* · 28K likes · 11K reposts
>
> Video frame analysis: Cable news panel, four guests. Lower-third identifies two speakers. Chyron reads "BREAKING: Senate vote delayed." Studio lighting, no field reporting context.
>
> **Engagement trend:** Repost-to-like ratio averaged 0.44 this week, above his 90-day baseline of 0.31 — indicating unusually high amplification of his content.

---

### Sentiment extraction — Bitcoin

```
/grok-x "Bitcoin sentiment on X right now" --extract sentiment
```

**Output:**

```json
{
  "overall_sentiment": "cautiously bullish",
  "sentiment_score": 0.41,
  "key_claims": [
    {
      "claim": "The ETF inflow numbers suggest institutional accumulation is quietly accelerating despite retail uncertainty.",
      "frequency": "high",
      "representative_handle": "woonomic"
    },
    {
      "claim": "The halving is already priced in. Anyone expecting a 2020-style run is going to be disappointed.",
      "frequency": "moderate",
      "representative_handle": "PeterLBrandt"
    },
    {
      "claim": "On-chain data shows long-term holders are not selling. Diamond hands thesis remains intact.",
      "frequency": "high",
      "representative_handle": "glassnodealerts"
    },
    {
      "claim": "Macro headwinds from Fed policy are suppressing the ceiling. $120K is the new realistic target, not $250K.",
      "frequency": "moderate",
      "representative_handle": "RaoulGMI"
    },
    {
      "claim": "Altcoins are bleeding against BTC. Capital is rotating into Bitcoin dominance as a flight to safety.",
      "frequency": "moderate",
      "representative_handle": "CryptoCobain"
    }
  ],
  "notable_accounts": [
    { "handle": "woonomic", "stance": "bullish", "influence_tier": "high" },
    { "handle": "PeterLBrandt", "stance": "skeptical", "influence_tier": "high" },
    { "handle": "saylor", "stance": "strongly bullish", "influence_tier": "very high" },
    { "handle": "PrestonPysh", "stance": "bullish", "influence_tier": "medium" }
  ]
}
```

---

### Timeline extraction — xAI announcements

```
/grok-x "xAI product announcements in the last 90 days" --extract timeline --from 2025-12-01
```

**Output:**

```json
{
  "events": [
    {
      "date": "2025-12-11",
      "source_handle": "xai",
      "event": "Grok 3 released to Premium+ subscribers with significantly improved reasoning and a new 'Think' mode for extended chain-of-thought responses.",
      "significance": "major product launch",
      "url": "https://x.com/xai/status/186634291000000001"
    },
    {
      "date": "2025-12-19",
      "source_handle": "elonmusk",
      "event": "Announced that Grok will be integrated directly into Tesla vehicles, enabling voice-driven AI assistance using real-time X data.",
      "significance": "major partnership / product expansion",
      "url": "https://x.com/elonmusk/status/186712940000000001"
    },
    {
      "date": "2026-01-08",
      "source_handle": "xai",
      "event": "Aurora image generation model launched inside Grok on X. Available to all Premium subscribers.",
      "significance": "new capability launch",
      "url": "https://x.com/xai/status/187700120000000001"
    },
    {
      "date": "2026-02-03",
      "source_handle": "xai",
      "event": "Grok API updated with Responses API (/v1/responses) support, enabling native x_search, web_search, and code_interpreter tool use.",
      "significance": "developer platform update",
      "url": "https://x.com/xai/status/188820340000000001"
    },
    {
      "date": "2026-02-27",
      "source_handle": "xai",
      "event": "Grok-4 model family announced. Grok-4-0709 positioned as flagship reasoning model; fast variants released for latency-sensitive workloads.",
      "significance": "major model release",
      "url": "https://x.com/xai/status/189731500000000001"
    }
  ]
}
```

---

### Cross-platform research with citations

```
/grok-x "Are there signs of a chip export control reversal?" --web --citations
```

**Output:**

> **Chip Export Control Reversal — Cross-platform Analysis**
>
> Signals on X are mixed but trending toward cautious optimism. Several accounts in the semiconductor and policy space are reporting that behind-the-scenes negotiations between Commerce Department officials and industry lobbyists have resumed after a four-month pause.
>
> @SemiAnalysis flagged a detail buried in a Commerce Department procedural notice: the comment period for the existing BIS framework has been extended by 60 days, which they interpret as a sign the administration is reconsidering the rule's scope before finalizing it.
>
> @KaraSwisher cited a source at a major US fab who described the current rules as "administratively unworkable" and said they expected "significant carve-outs" within the quarter.
>
> Web search corroborates the procedural extension. The Reuters piece from Feb 28 confirms the BIS extension is formal, not speculative. The Bloomberg terminal note referenced on X but paywalled is consistent with the fab-side sourcing @KaraSwisher cited.
>
> **Assessment:** No formal reversal is imminent, but the procedural extension and resumed lobbying meetings suggest the rule's final form will be materially softer than the November 2025 draft.
>
> ---
>
> **Citations:**
> - https://x.com/SemiAnalysis/status/189600234000000001
> - https://x.com/karaswisher/status/189588901000000001
> - https://www.reuters.com/technology/us-extends-chip-export-comment-period-2026-02-28/
> - https://www.bloomberg.com/news/articles/2026-02-27/bis-chip-rule-industry-negotiations

---

### Data analysis — tech layoffs

```
/grok-x "Tech layoff announcements this month" --analyze --from 2026-02-01
```

**Output:**

> **Tech Layoff Activity — February 2026 Analysis**
>
> Grok searched X for layoff announcements and ran quantitative analysis via code interpreter across 847 relevant posts from Feb 1–Mar 4, 2026.
>
> **By company (posts mentioning layoffs):**
> | Company | Posts | Estimated headcount reduction |
> |---------|-------|-------------------------------|
> | Salesforce | 143 | ~1,200 |
> | Intel | 98 | ~2,800 |
> | Snap | 67 | ~400 |
> | Twilio | 54 | ~350 |
> | Workday | 41 | ~600 |
>
> **Posting velocity:** Layoff-related posts peaked on Feb 14 (Valentine's Day — 203 posts in 24h) and again on Feb 28 (end-of-month HR cycles — 178 posts).
>
> **Sentiment in layoff posts:** 61% negative/critical, 24% neutral/informational, 15% supportive of company rationale. The supportive cluster skews toward accounts in finance and investor relations.
>
> **Geographic signal:** 71% of geo-tagged posts originated from US accounts, 14% from India (Salesforce and Workday have large India engineering hubs), 8% from UK.
>
> **Most amplified single post:** An Intel engineer's firsthand account of receiving a severance email with 48 hours notice — 94K likes, 41K reposts, 6.2K replies.
>
> **Conclusion:** February 2026 is tracking ~18% above the rolling 6-month average for layoff post volume. The Intel and Salesforce announcements are dominating signal. No signs of a sectoral recovery narrative emerging yet.

---

## Model guide

**Default — `grok-4-1-fast-reasoning`**

The default for all queries. Uses extended reasoning to produce thorough, well-organized analysis. Best for open-ended research, complex questions, and anything where quality matters more than latency. Handles `--web` and `--analyze` well.

**`--fast` — `grok-4-1-fast-non-reasoning`**

Non-reasoning variant. Significantly lower latency and cost. Use for simple lookups ("What did @naval post today?"), quick quote pulls, or when you need results in seconds rather than tens of seconds. Also auto-selected when using `--extract`, because structured output with tools requires a non-reasoning model.

**`--deep` — `grok-4-0709`**

The flagship model. Use when you need maximum analytical depth — complex geopolitical analysis, dense technical topics, or queries where the reasoning chain itself matters. Higher cost and latency. Not recommended for routine searches.

---

## Constraints

The following limitations come from the xAI API and cannot be worked around:

- `--handles` and `--exclude` cannot be combined in the same query. Use one or the other.
- `--analyze` and `--extract` cannot be combined. Choose quantitative analysis or structured JSON output, not both.
- `--extract` automatically selects `grok-4-1-fast-non-reasoning` regardless of `--fast` or `--deep`. Structured output with tools requires a non-reasoning model.
- `--handles` and `--exclude` each accept a maximum of 10 handles.
- `--videos` only works with `x_search`. It has no effect when combined with `--web` alone.
- Date values must be in `YYYY-MM-DD` format.

---

## License

MIT License. See [LICENSE](LICENSE) for details.
