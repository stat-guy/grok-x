# grok-x

**Real-time X Intelligence powered by Grok**

Search, monitor, analyze, and extract structured intelligence from X (Twitter) using Grok's native tools — real-time access to X via the xAI Responses API. Supports both **Grok-native** (prompt-based skill) and **Claude Code** (Python helper script) workflows.

---

## What it does

`/grok-x` brings five distinct capabilities:

**X Search** — Grok's native `x_search` tool queries the live X platform. Monitor specific accounts, filter by date range, and analyze embedded images and videos in posts.

**Video Understanding** — Enable `enable_video_understanding: true` to analyze video clips, body language, facial expressions, TV appearances, and optics from X posts. Especially useful for accounts like @atrupar and @Acyn.

**Cross-platform Research** — Combine `x_search` with `web_search` to verify claims, find corroborating sources, and get a full picture across X and the open web.

**Data Analysis** — Activate `code_interpreter` for posting frequency, engagement trends, sentiment over time, and other quantitative signals.

**Structured Extraction** — Get typed JSON output using six built-in schemas: sentiment, narrative, timeline, profiles, claims, and visual content analysis.

---

## Prerequisites

- Python 3.9 or later
- An xAI API key (see [Getting an xAI API key](#getting-an-xai-api-key) below)
- One of:
  - [Grok](https://grok.com/) — uses the native skill directly
  - [Claude Code](https://claude.ai/code) — uses the Python helper script

---

## Installation

### Grok-native (recommended)

Copy `SKILL.md` into your Grok skills directory:

```bash
mkdir -p ~/.grok/skills/grok-x
cp SKILL.md ~/.grok/skills/grok-x/
```

The Grok-native version uses Grok's built-in `x_search`, `web_search`, and `code_interpreter` tools directly — no Python script required.

### Claude Code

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

Add your xAI API key to your environment or settings:

**Grok:** Configure via Grok's settings or environment.

**Claude Code:** Add to `~/.claude/settings.json`:

```json
{
  "env": {
    "XAI_API_KEY": "xai-your-key-here",
    "GROK_X_DEFAULT_MODEL": "grok-4-1-fast-reasoning"
  }
}
```

`GROK_X_DEFAULT_MODEL` is optional. If omitted, defaults to `grok-4-1-fast-reasoning`. Override per-query with `--fast` or `--deep` flags.

---

## Getting an xAI API key

1. Go to [console.x.ai](https://console.x.ai)
2. Sign in with your X account
3. Navigate to **API Keys** in the left sidebar
4. Click **Create key**
5. Copy the key and add it to your configuration

xAI API keys begin with `xai-`.

---

## Usage

### Grok-native

Invoke the skill directly in a Grok session:

```
/grok-x <query or analysis request>
```

Grok uses its built-in tools (`x_search`, `web_search`, `code_interpreter`) based on the query context. Video understanding is automatically enabled when the query involves video content.

### Claude Code

Invoke from within a Claude Code session:

```
/grok-x <query or analysis request>
```

Or run the Python script directly:

```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "<query>" [flags]
```

---

## Capabilities

### Tool combinations

| Mode | Tools activated | Best for |
|------|----------------|----------|
| Default | `x_search` | General X research |
| `--web` | `x_search` + `web_search` | Cross-platform verification |
| `--analyze` | `x_search` + `code_interpreter` | Trend stats, frequency analysis, engagement |
| `--extract SCHEMA` | `x_search` + structured output | Typed JSON extraction |
| `--images` | Adds `enable_image_understanding` | Charts, screenshots, memes in posts |
| `--videos` | Adds `enable_video_understanding` | Videos, body language, optics in posts |

### Model selection (Claude Code)

| Flag | Model | Use when |
|------|-------|----------|
| (none) | `grok-4-1-fast-reasoning` | Default — complex analysis |
| `--fast` | `grok-4-1-fast-non-reasoning` | Quick lookups |
| `--deep` | `grok-4-0709` | Maximum depth, higher cost |
| `--extract` | `grok-4-1-fast-non-reasoning` | Auto-selected — required for structured output with tools |

### X Search flags (Claude Code)

| Flag | Description | Limit |
|------|-------------|-------|
| `--handles h1,h2` | Focus on specific accounts (@ optional) | Max 10 |
| `--exclude h1,h2` | Exclude accounts (cannot combine with `--handles`) | Max 10 |
| `--from YYYY-MM-DD` | Start of date range | — |
| `--to YYYY-MM-DD` | End of date range | — |
| `--images` / `-i` | Analyse images in posts | — |
| `--videos` / `-v` | Analyse videos in posts | — |

### Tool flags (Claude Code)

| Flag | Adds |
|------|------|
| `--web` / `-w` | `web_search` alongside `x_search` |
| `--analyze` / `-a` | `code_interpreter` for data analysis |
| `--extract SCHEMA` | Structured JSON output |

### Output flags (Claude Code)

| Flag | Effect |
|------|--------|
| `--citations` / `-c` | Print all citation URLs after response |
| `--no-stream` | Disable streaming |

---

## Structured extraction schemas

Use `--extract <schema>` (Claude Code) or request structured output directly (Grok-native) for typed JSON.

| Schema | Returns |
|--------|---------|
| `sentiment` | `overall_sentiment`, `sentiment_score` (-1 to 1), `key_claims[]`, `notable_accounts[]` |
| `narrative` | `dominant_narratives[]`, `emerging_narratives[]`, `counter_narratives[]` |
| `timeline` | `events[]` with `date`, `source_handle`, `significance`, `url` |
| `profiles` | Per-handle: `posting_style`, `main_topics[]`, `key_positions[]`, `recent_notable_posts[]` |
| `claims` | `claims[]` with `attribution`, `claim_type`, `verifiable` flag, `context`, `url` |
| `visual` | `body_language_notes[]`, `facial_expressions[]`, `optics[]` (video understanding) |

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
> Video frame analysis: Senate hearing chamber. Two individuals visible — one at the witness table, one at the dais. Caption overlay from C-SPAN feed. Body language of the witness shows visible tension.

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
      "claim": "The ETF inflow numbers suggest institutional accumulation is quietly accelerating.",
      "frequency": "high",
      "representative_handle": "woonomic"
    },
    {
      "claim": "On-chain data shows long-term holders are not selling.",
      "frequency": "high",
      "representative_handle": "glassnodealerts"
    }
  ],
  "notable_accounts": [
    { "handle": "woonomic", "stance": "bullish", "influence_tier": "high" },
    { "handle": "saylor", "stance": "strongly bullish", "influence_tier": "very high" }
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
> Signals on X are mixed but trending toward cautious optimism. Several accounts in the semiconductor and policy space report that negotiations between Commerce Department officials and industry lobbyists have resumed.
>
> @SemiAnalysis flagged a detail in a Commerce Department procedural notice: the comment period for the existing BIS framework has been extended by 60 days, interpreted as a sign the administration is reconsidering the rule's scope.
>
> Web search corroborates the procedural extension. Reuters confirms the BIS extension is formal, not speculative.
>
> **Assessment:** No formal reversal is imminent, but the procedural extension suggests the rule's final form will be materially softer than the November 2025 draft.

---

## Constraints

The following limitations come from the xAI API:

- `--handles` and `--exclude` cannot be combined in the same query
- `--analyze` and `--extract` cannot be combined
- `--extract` automatically selects `grok-4-1-fast-non-reasoning` (structured output with tools requires a non-reasoning model)
- `--handles` and `--exclude` each accept a maximum of 10 handles
- `--videos` only works with `x_search` (not `web_search`)
- Date values must be in `YYYY-MM-DD` format

---

## Shell Injection Pre-loading (Claude Code)

The Claude Code skill (`SOURCE_CLAUDE_SKILL.md`) uses Claude Code's `!command` shell injection syntax to pre-load context at invocation time, before any user query is processed.

| Injection | Command | Eliminates |
|-----------|---------|------------|
| UTC time | `date -u +"%Y-%m-%dT%H:%M:%SZ"` | Training-data date drift on relative queries ("recent", "this week", "today") |
| Venv health | `python3 -c "import openai; ..."` | Silent broken-install failures mid-session |
| API key check | `[[ -n "$XAI_API_KEY" ]]` | Unclear auth errors after making API calls |

The UTC timestamp is especially important for a real-time search tool: without it, Claude may compute `--from`/`--to` date flags against its training cutoff rather than the current date.

---

## File structure

| File | Purpose |
|------|---------|
| `SKILL.md` | Grok-native skill definition (prompt-based, no script needed) |
| `SOURCE_CLAUDE_SKILL.md` | Claude Code skill definition (references Python script, includes shell injection pre-loading) |
| `grok_x.py` | Python helper script for Claude Code integration |
| `install.sh` | One-line installer for Claude Code |

---

## License

MIT License. See [LICENSE](LICENSE) for details.
