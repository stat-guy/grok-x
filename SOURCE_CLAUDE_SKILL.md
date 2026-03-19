---
name: grok-x
description: X (Twitter) intelligence powered by the Grok API — real-time X search with handle monitoring, cross-platform research, data analysis, and structured extraction of sentiment, narratives, timelines, profiles, and claims.
argument-hint: <query or analysis request>
user-invocable: true
disable-model-invocation: true
---

# /grok-x — X Intelligence Skill

Real-time X (Twitter) intelligence using Grok's native `x_search` tool via the Responses API (`/v1/responses`). Supersedes the old `grok-search-mcp` approach which used the legacy chat/completions endpoint.

**Script:** `~/.claude/skills/grok-x/grok_x.py`
**Python:** `~/.claude/skills/grok-x/.venv/bin/python3` (dedicated venv with `openai` installed)
**Requires:** `XAI_API_KEY` env var

---

## Pre-loaded Context

The following run at invocation time — use this data directly rather than running extra commands:

!date -u +"%Y-%m-%dT%H:%M:%SZ"
!~/.claude/skills/grok-x/.venv/bin/python3 -c "import openai; print('grok_x venv: ok (openai==' + openai.__version__ + ')')" 2>/dev/null || echo "grok_x venv: MISSING — run install.sh"
![[ -n "$XAI_API_KEY" ]] && echo "XAI_API_KEY: set (${#XAI_API_KEY} chars)" || echo "XAI_API_KEY: MISSING — add to ~/.claude/settings.json env block"

Use the injected UTC time to compute concrete `--from`/`--to` date flags whenever the user says "recent", "this week", "today", "last N days", etc. Never fall back to training-data dates.

---

## Tool combinations

| Mode | Tools activated | Best for |
|------|----------------|----------|
| Default | `x_search` | General X research |
| `--web` | `x_search` + `web_search` | Cross-platform verification |
| `--analyze` | `x_search` + `code_interpreter` | Trend stats, frequency analysis, engagement |
| `--extract SCHEMA` | `x_search` + structured output | Typed JSON extraction |
| `--images` | Adds `enable_image_understanding` | Charts, screenshots, memes in posts |
| `--videos` | Adds `enable_video_understanding` | Videos in posts (X Search exclusive) |

---

## Model selection

| Flag | Model | Use when |
|------|-------|----------|
| (none) | `grok-4-1-fast-reasoning` | Default — complex analysis |
| `--fast` | `grok-4-1-fast-non-reasoning` | Quick lookups |
| `--deep` | `grok-4-0709` | Maximum depth, higher cost |
| `--extract` | `grok-4-1-fast-non-reasoning` | Auto-selected — required for structured output with tools |

---

## Command reference

```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "<query>" [flags]
```

### X Search flags
| Flag | Description | Limit |
|------|-------------|-------|
| `--handles h1,h2` | Focus on specific accounts (`@` optional) | Max 10 |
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
| `--extract SCHEMA` | Structured JSON output (see schemas below) |

### Output flags
| Flag | Effect |
|------|--------|
| `--citations` / `-c` | Print all citation URLs after response |
| `--no-stream` | Disable streaming |

---

## Structured extract schemas

Use `--extract <schema>` for guaranteed-typed JSON output. Cannot combine with `--analyze`.

| Schema | Returns |
|--------|---------|
| `sentiment` | `overall_sentiment`, `sentiment_score` (-1 to 1), `key_claims[]`, `notable_accounts[]` |
| `narrative` | `dominant_narratives[]`, `emerging_narratives[]`, `counter_narratives[]` |
| `timeline` | `events[]` with date, source_handle, significance, url |
| `profiles` | Per-handle: `posting_style`, `main_topics[]`, `key_positions[]`, `recent_notable_posts[]` |
| `claims` | `claims[]` with attribution, claim_type, verifiable flag, context, url |

---

## Workflows

### 1. General X search
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "What is happening with AI regulation on X?"
```

### 2. Monitor specific accounts
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "AI and chip policy views" \
  --handles naval,balajis,pmarca --from 2025-01-01 --citations
```

### 3. Cross-platform research (X + web)
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "SpaceX Starship latest" \
  --web --from 2025-02-01 --citations
```

### 4. Data analysis with code execution
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "Analyse posting patterns and sentiment trends for Bitcoin on X this month" \
  --analyze --from 2025-02-01 --to 2025-03-01
```

### 5. Handle analysis with visual content
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "What is @elonmusk communicating?" \
  --handles elonmusk --images --videos --citations
```

### 6. Exclude noise sources
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "Grok API developer feedback" \
  --exclude openai,google,anthropic --from 2025-01-01
```

### 7. Structured sentiment extraction
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "Bitcoin and crypto sentiment on X this week" \
  --extract sentiment --from 2025-02-24
```

### 8. Extract narrative landscape
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "AI safety discourse on X" \
  --extract narrative --web
```

### 9. Build event timeline
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "xAI product announcements" \
  --extract timeline --handles xai --from 2025-01-01
```

### 10. Profile key accounts
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "Profile these AI thought leaders on X" \
  --handles karpathy,ylecun,sama --extract profiles
```

### 11. Claims extraction with attribution
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "Claims being made about AGI on X" \
  --extract claims --from 2025-01-01 --web
```

### 12. Deep analysis on a topic
```bash
~/.claude/skills/grok-x/.venv/bin/python3 ~/.claude/skills/grok-x/grok_x.py "Comprehensive analysis of the tariff debate on X" \
  --deep --web --images --citations
```

---

## Key differences from grok-search-mcp

| Old (grok-search-mcp) | New (/grok-x) |
|-----------------------|---------------|
| `/v1/chat/completions` + `search_parameters` | `/v1/responses` with native tools |
| `grok-3-latest` only | Grok 4 family with reasoning |
| No image understanding | `--images` flag |
| No video understanding | `--videos` flag (X exclusive) |
| No code execution | `--analyze` mode |
| No structured output | `--extract` with 5 schemas |
| No handle exclusion | `--exclude` flag |
| Manual JSON parsing hacks | Native citation extraction |
| Basic/comprehensive prompt tricks | Real API tool combinations |

---

## Important constraints

- `--handles` and `--exclude` cannot be combined (xAI API limitation)
- `--analyze` and `--extract` cannot be combined
- `--extract` auto-selects non-reasoning model regardless of `--fast`/`--deep`
- Max 10 handles for `--handles` or `--exclude`
- `--videos` only works with `x_search` (not `web_search`)
- Date format must be `YYYY-MM-DD`
