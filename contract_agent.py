#!/usr/bin/env python3
"""
Contract Risk Review Agent
Analyzes contracts for auto-renewal, fee, and data sharing risks.

Usage:
    python contract_agent.py contract.txt
    cat contract.txt | python contract_agent.py

Requires:
    pip install openai
"""
import sys
import json
import argparse
import os
from openai import OpenAI

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
MODEL = "qwen/qwen3-coder:free"

SYSTEM_PROMPT = """You are a contract risk analysis expert. Review contracts and identify risky clauses across exactly three categories.

CATEGORY 1 — auto_renewal
Clauses that automatically renew the contract:
- Automatic renewal / rollover language
- Required notice periods to cancel (especially short ones)
- Price escalation on renewal
- Extended commitment traps

CATEGORY 2 — fees
Hidden or problematic fee clauses:
- Early termination fees (ETFs) or cancellation penalties
- Hidden charges (activation, equipment rental, paper billing, overage)
- Unilateral price increase rights ("we may change fees at any time")
- Liquidated damages clauses

CATEGORY 3 — data_sharing
Clauses that expose user data:
- Sharing with third parties or affiliates
- Selling or monetizing user data
- Opt-out defaults (you're in unless you act)
- Broad data retention after account closure
- Behavioral profiling or tracking

Instructions:
- For each category, find ALL relevant clauses
- Quote the EXACT text from the contract for each finding
- Explain the specific risk in plain language
- Score each category 1-10 (1=no risk, 10=extreme risk)
- Compute an overall_score as a weighted average across the three categories
- Write a 1-2 sentence plain-English summary of the contract's overall risk

You MUST respond with ONLY valid JSON in this exact structure:
{
  "auto_renewal": {
    "score": <integer 1-10>,
    "findings": [
      {"quote": "<exact text>", "explanation": "<plain English risk>"}
    ]
  },
  "fees": {
    "score": <integer 1-10>,
    "findings": [
      {"quote": "<exact text>", "explanation": "<plain English risk>"}
    ]
  },
  "data_sharing": {
    "score": <integer 1-10>,
    "findings": [
      {"quote": "<exact text>", "explanation": "<plain English risk>"}
    ]
  },
  "overall_score": <integer 1-10>,
  "summary": "<1-2 sentence overall assessment>"
}

If a category has no relevant clauses, use an empty findings array and score of 1.
Return ONLY the JSON object. No markdown, no explanation outside the JSON."""


def analyze_contract(contract_text: str) -> dict:
    client = OpenAI(
        api_key=OPENROUTER_API_KEY,
        base_url="https://openrouter.ai/api/v1",
    )

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    "Analyze the following contract for risks:\n\n"
                    + contract_text
                ),
            },
        ],
        temperature=0.1,
    )

    raw = response.choices[0].message.content
    # Strip markdown code fences if the model wraps output in them
    if "```" in raw:
        import re
        match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
        if match:
            raw = match.group(1)
    return json.loads(raw)


def risk_label(score: int) -> str:
    if score <= 3:
        return "LOW"
    elif score <= 6:
        return "MEDIUM"
    elif score <= 8:
        return "HIGH"
    else:
        return "CRITICAL"


def print_report(analysis: dict, source: str) -> None:
    W = 72

    def divider(char="="):
        print(char * W)

    divider()
    print("  CONTRACT RISK ANALYSIS REPORT")
    print(f"  Source: {source}")
    print(f"  Model:  {MODEL}")
    divider()

    overall = analysis["overall_score"]
    print(f"\n  OVERALL RISK SCORE:  {overall}/10  [{risk_label(overall)}]")
    print(f"\n  {analysis['summary']}\n")

    categories = [
        ("AUTO-RENEWAL CLAUSES", "auto_renewal"),
        ("FEES & EARLY TERMINATION", "fees"),
        ("DATA SHARING & PRIVACY", "data_sharing"),
    ]

    for title, key in categories:
        cat = analysis[key]
        score = cat["score"]
        findings = cat["findings"]

        divider("─")
        print(f"  {title}  —  {score}/10 [{risk_label(score)}]")
        divider("─")

        if not findings:
            print("  No issues found.\n")
            continue

        for i, f in enumerate(findings, 1):
            quote = f["quote"]
            explanation = f["explanation"]

            # Wrap long quotes at 65 chars
            if len(quote) > 65:
                quote = quote[:65].rstrip() + "…"

            print(f"\n  [{i}] \"{quote}\"")
            # Word-wrap explanation at ~66 chars
            words = explanation.split()
            line = "      → "
            for word in words:
                if len(line) + len(word) + 1 > 72:
                    print(line)
                    line = "        " + word + " "
                else:
                    line += word + " "
            if line.strip():
                print(line)

        print()

    divider()
    print("  END OF REPORT")
    divider()


def main():
    parser = argparse.ArgumentParser(
        description="Analyze a contract for auto-renewal, fee, and data-sharing risks."
    )
    parser.add_argument(
        "file",
        nargs="?",
        help="Path to contract file. Reads from stdin if omitted.",
    )
    args = parser.parse_args()

    if args.file:
        try:
            with open(args.file, "r", encoding="utf-8") as fh:
                contract_text = fh.read()
            source = args.file
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Reading contract from stdin (Ctrl+D when done)…", file=sys.stderr)
        contract_text = sys.stdin.read()
        source = "stdin"

    if not contract_text.strip():
        print("Error: no contract text provided.", file=sys.stderr)
        sys.exit(1)

    print(f"Analyzing with {MODEL}…", file=sys.stderr)

    try:
        analysis = analyze_contract(contract_text)
    except json.JSONDecodeError as e:
        print(f"Error: model returned invalid JSON: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)

    print_report(analysis, source)


if __name__ == "__main__":
    main()
