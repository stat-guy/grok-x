#!/Users/kairi/.claude/skills/grok-x/.venv/bin/python3
"""
grok_x.py — X Intelligence helper for the /grok-x Claude Code skill.
Uses the Grok Responses API (/v1/responses) with native x_search, web_search,
code_interpreter, and structured output extraction.
"""

import argparse
import json
import os
import sys

try:
    from openai import OpenAI
except ImportError:
    print("Error: openai package required. Run: pip install openai", file=sys.stderr)
    sys.exit(1)

# ── Structured output schemas ────────────────────────────────────────────────

SCHEMAS = {
    "sentiment": {
        "type": "object",
        "properties": {
            "topic": {"type": "string"},
            "timeframe": {"type": "string"},
            "overall_sentiment": {"type": "string"},
            "sentiment_score": {"type": "number", "description": "-1.0 (very bearish) to 1.0 (very bullish)"},
            "key_claims": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "claim": {"type": "string"},
                        "handle": {"type": "string"},
                        "sentiment": {"type": "string"},
                        "url": {"type": "string"}
                    },
                    "required": ["claim", "handle", "sentiment", "url"],
                    "additionalProperties": False
                }
            },
            "notable_accounts": {"type": "array", "items": {"type": "string"}},
            "visual_content_summary": {"type": "string"},
            "summary": {"type": "string"}
        },
        "required": ["topic", "timeframe", "overall_sentiment", "sentiment_score",
                     "key_claims", "notable_accounts", "visual_content_summary", "summary"],
        "additionalProperties": False
    },
    "narrative": {
        "type": "object",
        "properties": {
            "topic": {"type": "string"},
            "dominant_narratives": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "narrative": {"type": "string"},
                        "sentiment": {"type": "string"},
                        "key_accounts": {"type": "array", "items": {"type": "string"}},
                        "evidence": {"type": "string"}
                    },
                    "required": ["narrative", "sentiment", "key_accounts", "evidence"],
                    "additionalProperties": False
                }
            },
            "emerging_narratives": {"type": "array", "items": {"type": "string"}},
            "counter_narratives": {"type": "array", "items": {"type": "string"}},
            "summary": {"type": "string"}
        },
        "required": ["topic", "dominant_narratives", "emerging_narratives",
                     "counter_narratives", "summary"],
        "additionalProperties": False
    },
    "timeline": {
        "type": "object",
        "properties": {
            "topic": {"type": "string"},
            "events": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "date": {"type": "string"},
                        "event": {"type": "string"},
                        "source_handle": {"type": "string"},
                        "significance": {"type": "string"},
                        "url": {"type": "string"}
                    },
                    "required": ["date", "event", "source_handle", "significance", "url"],
                    "additionalProperties": False
                }
            },
            "summary": {"type": "string"}
        },
        "required": ["topic", "events", "summary"],
        "additionalProperties": False
    },
    "profiles": {
        "type": "object",
        "properties": {
            "profiles": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "handle": {"type": "string"},
                        "posting_style": {"type": "string"},
                        "main_topics": {"type": "array", "items": {"type": "string"}},
                        "key_positions": {"type": "array", "items": {"type": "string"}},
                        "recent_notable_posts": {"type": "array", "items": {"type": "string"}},
                        "influence_assessment": {"type": "string"}
                    },
                    "required": ["handle", "posting_style", "main_topics", "key_positions",
                                 "recent_notable_posts", "influence_assessment"],
                    "additionalProperties": False
                }
            },
            "summary": {"type": "string"}
        },
        "required": ["profiles", "summary"],
        "additionalProperties": False
    },
    "claims": {
        "type": "object",
        "properties": {
            "topic": {"type": "string"},
            "claims": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "claim": {"type": "string"},
                        "attributed_to": {"type": "string"},
                        "claim_type": {"type": "string", "description": "factual|opinion|prediction|allegation"},
                        "verifiable": {"type": "boolean"},
                        "context": {"type": "string"},
                        "url": {"type": "string"}
                    },
                    "required": ["claim", "attributed_to", "claim_type", "verifiable", "context", "url"],
                    "additionalProperties": False
                }
            },
            "summary": {"type": "string"}
        },
        "required": ["topic", "claims", "summary"],
        "additionalProperties": False
    }
}

# ── System prompts ────────────────────────────────────────────────────────────

def build_system_prompt(args) -> str:
    if args.extract:
        return (
            "You are an X (Twitter) intelligence analyst. "
            "Use x_search to gather posts and extract structured data. "
            "Be comprehensive and accurate. Include specific @handles and post URLs. "
            "Return ONLY valid JSON matching the requested schema."
        )
    if args.analyze:
        return (
            "You are an X (Twitter) intelligence analyst with data science capabilities. "
            "Use x_search to gather posts, then use code_interpreter to analyse patterns: "
            "posting frequency, engagement trends, sentiment over time, key themes. "
            "Present findings with specific data, direct quotes, and citations."
        )
    handle_ctx = ""
    if args.handles:
        handles_fmt = ", ".join("@" + h.lstrip("@") for h in args.handles)
        handle_ctx = f" Focus exclusively on posts from: {handles_fmt}."
    web_ctx = " Cross-reference X posts with broader web sources." if args.web else ""
    media_ctx = ""
    if args.images or args.videos:
        parts = []
        if args.images:
            parts.append("images")
        if args.videos:
            parts.append("videos")
        media_ctx = f" Actively analyse {' and '.join(parts)} found in posts."
    return (
        "You are an X (Twitter) intelligence analyst powered by Grok. "
        "Use x_search to find real-time posts and provide thorough analysis."
        f"{handle_ctx}{web_ctx}{media_ctx} "
        "Include direct quotes, @handle attributions, and citation URLs throughout."
    )

# ── Core ──────────────────────────────────────────────────────────────────────

def build_tools(args):
    x_tool = {"type": "x_search"}
    if args.handles:
        x_tool["allowed_x_handles"] = args.handles[:10]
    if args.exclude:
        x_tool["excluded_x_handles"] = args.exclude[:10]
    if args.from_date:
        x_tool["from_date"] = args.from_date
    if args.to_date:
        x_tool["to_date"] = args.to_date
    if args.images:
        x_tool["enable_image_understanding"] = True
    if args.videos:
        x_tool["enable_video_understanding"] = True

    tools = [x_tool]

    if args.web:
        web_tool = {"type": "web_search"}
        if args.images:
            web_tool["enable_image_understanding"] = True
        tools.append(web_tool)

    if args.analyze:
        tools.append({"type": "code_interpreter"})

    return tools


def select_model(args):
    # Structured output with tools requires non-reasoning Grok 4 variants
    if args.extract:
        return "grok-4-1-fast-non-reasoning"
    if args.deep:
        return "grok-4-0709"
    if args.fast:
        return "grok-4-1-fast-non-reasoning"
    return os.environ.get("GROK_X_DEFAULT_MODEL", "grok-4-1-fast-reasoning")


def print_response(response, show_citations: bool):
    """Extract and print text + citations from a Responses API response object."""
    text_parts = []
    citations = []

    for item in response.output:
        item_type = getattr(item, "type", "")
        if item_type == "message":
            for content in getattr(item, "content", []):
                c_type = getattr(content, "type", "")
                if c_type == "output_text":
                    text_parts.append(getattr(content, "text", ""))
                    for ann in getattr(content, "annotations", []):
                        url = getattr(ann, "url", None)
                        title = getattr(ann, "title", None)
                        if url:
                            citations.append((title, url))

    if text_parts:
        print("\n".join(text_parts))

    if show_citations and citations:
        print("\n── Citations ──")
        for i, (title, url) in enumerate(citations, 1):
            label = f"[{title}]" if title else f"[{i}]"
            print(f"  {label} {url}")


def run(args):
    api_key = os.environ.get("XAI_API_KEY")
    if not api_key:
        print("Error: XAI_API_KEY environment variable not set", file=sys.stderr)
        print("Get a key at: https://console.x.ai/", file=sys.stderr)
        sys.exit(1)

    if args.handles and args.exclude:
        print("Error: --handles and --exclude cannot be combined (xAI API limitation)", file=sys.stderr)
        sys.exit(1)

    if args.analyze and args.extract:
        print("Error: --analyze and --extract cannot be combined", file=sys.stderr)
        sys.exit(1)

    client = OpenAI(api_key=api_key, base_url="https://api.x.ai/v1")

    model = select_model(args)
    tools = build_tools(args)
    system_prompt = build_system_prompt(args)

    input_messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": args.query},
    ]

    req = dict(model=model, input=input_messages, tools=tools)

    # Structured extraction — non-streaming, guaranteed schema output
    if args.extract:
        req["text"] = {
            "format": {
                "type": "json_schema",
                "name": args.extract,
                "schema": SCHEMAS[args.extract],
                "strict": True,
            }
        }
        response = client.responses.create(**req)
        for item in response.output:
            if getattr(item, "type", "") == "message":
                for content in getattr(item, "content", []):
                    if getattr(content, "type", "") == "output_text":
                        try:
                            data = json.loads(content.text)
                            print(json.dumps(data, indent=2))
                        except json.JSONDecodeError:
                            print(content.text)
        return

    # Streaming text output (default)
    if not args.no_stream:
        req["stream"] = True
        try:
            stream = client.responses.create(**req)
            citations = []
            for event in stream:
                t = getattr(event, "type", "")
                if t == "response.output_text.delta":
                    delta = getattr(event, "delta", "")
                    if isinstance(delta, str):
                        print(delta, end="", flush=True)
                    elif hasattr(delta, "text"):
                        print(delta.text, end="", flush=True)
                elif t == "response.completed":
                    resp = getattr(event, "response", None)
                    if resp:
                        for item in getattr(resp, "output", []):
                            if getattr(item, "type", "") == "message":
                                for c in getattr(item, "content", []):
                                    for ann in getattr(c, "annotations", []):
                                        url = getattr(ann, "url", None)
                                        title = getattr(ann, "title", None)
                                        if url:
                                            citations.append((title, url))
            print()  # final newline
            if args.citations and citations:
                print("\n── Citations ──")
                for i, (title, url) in enumerate(citations, 1):
                    label = f"[{title}]" if title else f"[{i}]"
                    print(f"  {label} {url}")
            return
        except Exception as e:
            print(f"\n[stream error: {e}, falling back to non-stream]", file=sys.stderr)

    # Non-streaming fallback / --no-stream
    response = client.responses.create(**req)
    print_response(response, show_citations=args.citations)


# ── CLI ───────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        prog="grok_x.py",
        description="X Intelligence via Grok Responses API",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python grok_x.py "What is Elon Musk saying about AI this week?"
  python grok_x.py "Bitcoin sentiment" --handles saylor,jack --images --citations
  python grok_x.py "SpaceX coverage" --web --from 2025-01-01 --to 2025-03-01
  python grok_x.py "Tesla discussion" --analyze --videos
  python grok_x.py "xAI announcements" --extract timeline --handles xai
  python grok_x.py "Crypto market mood" --extract sentiment --from 2025-02-01
  python grok_x.py "AI discourse" --extract narrative --exclude openai,google
        """,
    )

    parser.add_argument("query", help="Query or analysis request")

    x = parser.add_argument_group("X Search")
    x.add_argument("--handles", "-H",
                   help="Comma-separated handles to include (max 10, @ optional)")
    x.add_argument("--exclude", "-E",
                   help="Comma-separated handles to exclude (max 10, cannot use with --handles)")
    x.add_argument("--from", dest="from_date", metavar="YYYY-MM-DD",
                   help="Start date for search range")
    x.add_argument("--to", dest="to_date", metavar="YYYY-MM-DD",
                   help="End date for search range")
    x.add_argument("--images", "-i", action="store_true",
                   help="Analyse images found in X posts")
    x.add_argument("--videos", "-v", action="store_true",
                   help="Analyse videos found in X posts (X Search exclusive)")

    tools_g = parser.add_argument_group("Tools")
    tools_g.add_argument("--web", "-w", action="store_true",
                         help="Also search the web (x_search + web_search)")
    tools_g.add_argument("--analyze", "-a", action="store_true",
                         help="Add code_interpreter for data analysis")
    tools_g.add_argument("--extract", "-x", metavar="SCHEMA",
                         choices=list(SCHEMAS.keys()),
                         help=f"Extract structured JSON. Schemas: {', '.join(SCHEMAS.keys())}")

    model_g = parser.add_argument_group("Model")
    model_g.add_argument("--fast", action="store_true",
                         help="grok-4-1-fast-non-reasoning (quick lookups)")
    model_g.add_argument("--deep", action="store_true",
                         help="grok-4-0709 (most capable, higher cost)")

    out_g = parser.add_argument_group("Output")
    out_g.add_argument("--citations", "-c", action="store_true",
                       help="Print all citations after response")
    out_g.add_argument("--no-stream", action="store_true",
                       help="Disable streaming output")

    args = parser.parse_args()

    # Normalise handle lists
    if args.handles:
        args.handles = [h.strip().lstrip("@") for h in args.handles.split(",") if h.strip()]
    if args.exclude:
        args.exclude = [h.strip().lstrip("@") for h in args.exclude.split(",") if h.strip()]

    run(args)


if __name__ == "__main__":
    main()
