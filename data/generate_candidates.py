"""Generate a synthetic job description and 10 candidate profiles using OpenAI."""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from tenacity import retry, stop_after_attempt, wait_exponential

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
client = OpenAI()

MODEL = "gpt-4o-mini"
DATA_DIR = Path(__file__).resolve().parent


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def call_openai(prompt: str) -> str:
    """Call OpenAI API with retry logic."""
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.7,
    )
    return resp.choices[0].message.content.strip()


def generate_job_description() -> dict:
    """Generate a Senior Product Manager job description."""
    prompt = (
        "Generate a job description for a 'Senior Product Manager — B2B SaaS' role. "
        "Include: responsibilities (5-6 bullets), required skills (5-6 items), "
        "nice-to-haves (3-4 items), and experience level (6-8 years). "
        "Return ONLY valid JSON with keys: title, description. "
        "The description should be a single string with newlines."
    )
    raw = call_openai(prompt)
    raw = raw.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(raw)


def generate_candidates() -> list[dict]:
    """Generate 10 candidate profiles with mixed fit levels."""
    prompt = """Generate exactly 10 candidate profiles for a Senior Product Manager — B2B SaaS role.

Distribution:
- Candidates 01-03: STRONG fits (clear skill match, relevant experience, polished cover notes)
- Candidates 04-07: BORDERLINE fits (partial match, some gaps, decent but not great communication)
- Candidates 08-10: WEAK fits (wrong background, poor communication, irrelevant experience)

Each candidate must have:
- id: "candidate_01" through "candidate_10"
- name: realistic full name
- years_experience: integer
- skills: list of 4-6 skills
- cover_note: 3-4 sentences written by the candidate
- resume_summary: 4-5 sentence career summary

Return ONLY a valid JSON array. No markdown, no backticks, no preamble."""

    raw = call_openai(prompt)
    raw = raw.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(raw)


def main():
    """Generate and save synthetic data."""
    print("Generating job description...")
    jd = generate_job_description()
    jd_path = DATA_DIR / "job_description.json"
    jd_path.write_text(json.dumps(jd, indent=2))
    print(f"Saved: {jd_path}")

    print("Generating 10 candidate profiles...")
    candidates = generate_candidates()
    cand_path = DATA_DIR / "candidates.json"
    cand_path.write_text(json.dumps(candidates, indent=2))
    print(f"Saved: {cand_path} ({len(candidates)} candidates)")


if __name__ == "__main__":
    main()
