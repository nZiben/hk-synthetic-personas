#!/usr/bin/env python3
"""Prepare prompt payloads for persona survey simulation.

Dry-run is the default workflow here. To call an LLM provider, adapt
`call_model` with your approved provider/client and keep the JSON output schema.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


TEMPLATE = Path("sample_survey_prompt.md").read_text(encoding="utf-8")


def load_text(path_or_text: str) -> str:
    path = Path(path_or_text)
    if path.exists():
        return path.read_text(encoding="utf-8").strip()
    return path_or_text


def prompt_for(persona: dict, campaign: str, question: str) -> str:
    persona_card = persona.get("long_persona_card") or persona.get("short_persona_card")
    return (
        TEMPLATE.replace("{persona_card}", persona_card)
        .replace("{campaign_description}", campaign)
        .replace("{question}", question)
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--personas", default="hk_personas_100.jsonl")
    parser.add_argument("--campaign", required=True, help="Campaign text or path to a text file")
    parser.add_argument("--question", required=True, help="Survey question text or path to a text file")
    parser.add_argument("--out", default="survey_prompts.jsonl")
    parser.add_argument("--dry-run", action="store_true", help="Write prompts only; do not call any model")
    args = parser.parse_args()

    campaign = load_text(args.campaign)
    question = load_text(args.question)
    with Path(args.personas).open(encoding="utf-8") as f:
        personas = [json.loads(line) for line in f]

    with Path(args.out).open("w", encoding="utf-8") as f:
        for persona in personas:
            payload = {
                "persona_id": persona["persona_id"],
                "prompt": prompt_for(persona, campaign, question),
            }
            f.write(json.dumps(payload, ensure_ascii=False) + "\n")

    print(f"Wrote {len(personas)} prompt payloads to {args.out}")
    if not args.dry_run:
        print("No model call is implemented. Add an approved provider in call_model before live use.")


if __name__ == "__main__":
    main()
