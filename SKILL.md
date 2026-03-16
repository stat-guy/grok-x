---
name: grok-x
description: X intelligence powered by Grok's native Responses API tools with video understanding — real-time X search, cross-platform verification, data analysis, and structured extraction of narratives, sentiment, timelines, profiles, claims, and visual content from videos.
argument-hint: <query or analysis request>
user-invocable: true
---

# Grok X Intelligence

Use Grok's native `x_search` tool first for X/Twitter intelligence. When the query involves video clips, body language, facial expressions, TV appearances, or visual analysis (especially from accounts like @atrupar or @Acyn), enable `enable_video_understanding: true` on the `x_search` tool to activate the `view_x_video` capability.

Add `web_search` when the task needs cross-platform verification, and add `code_interpreter` when the user wants trend analysis, counting, clustering, or other quantitative work.

## Default behavior

- Prefer `x_search` for live X research, account monitoring, narrative tracking, and claim sourcing.
- When video content is relevant, enable `enable_video_understanding: true`.
- Add `web_search` when the task needs cross-platform verification.
- Add `code_interpreter` when the user wants trend analysis, counting, clustering, or other quantitative work.
- Keep results structured: summarize the dominant narratives, supporting evidence, notable accounts, and open uncertainties.
- When video understanding is used, comment on observable body language, facial expressions, tone, and optics where possible.

## Best-fit tasks

- Real-time topic research on X including visual/video content analysis
- Monitoring a set of handles or excluding noisy accounts
- Comparing how a story appears on X versus the web
- Building a timeline of events from posts and linked sources
- Extracting claims, sentiment, narratives, and account profiles
- Quantitative analysis of post patterns using code execution
- Visual analysis of video clips, body language, and optics from X posts

## Output shape

When the user asks for analysis, aim to include:

1. Brief answer or executive summary
2. Dominant narratives or findings
3. Notable accounts or sources
4. Evidence and uncertainty
5. Optional structured list or JSON when the user asks for extraction

## Structured extraction patterns

If the user wants structured output, return stable fields such as:

- `sentiment`: `overall_sentiment`, `sentiment_score`, `key_claims[]`, `notable_accounts[]`
- `narrative`: `dominant_narratives[]`, `emerging_narratives[]`, `counter_narratives[]`
- `timeline`: `events[]` with `date`, `source_handle`, `significance`, `url`
- `profiles`: per-account `posting_style`, `main_topics[]`, `key_positions[]`, `recent_notable_posts[]`
- `claims`: `claims[]` with `attribution`, `claim_type`, `verifiable`, `context`, `url`
- `visual`: `body_language_notes[]`, `facial_expressions[]`, `optics[]` (when video understanding is used)

## Constraints

- Use `x_search` for X-native work instead of inventing scraping flows.
- If the user wants cross-checking, explicitly combine `x_search` with `web_search`.
- If the user wants quantitative analysis, explicitly combine file/data work with `code_interpreter`.
- When video analysis is requested, enable video understanding and clearly note its use.
- Distinguish between what posts claim and what is independently verified.
- Prefer concise source-grounded summaries over hype.
