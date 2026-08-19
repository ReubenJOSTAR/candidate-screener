"""CLI runner: screen all candidates and print ranked results."""

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from agent.scorer import screen_candidate
from agent.ranker import rank_candidates, format_report

DATA_DIR = Path(__file__).resolve().parent / "data"


def main():
    """Load data, screen all candidates, rank, and print report."""
    jd_path = DATA_DIR / "job_description.json"
    cand_path = DATA_DIR / "candidates.json"

    if not jd_path.exists() or not cand_path.exists():
        print("Data files not found. Run: python data/generate_candidates.py")
        sys.exit(1)

    jd = json.loads(jd_path.read_text())
    candidates = json.loads(cand_path.read_text())
    jd_text = f"{jd['title']}\n\n{jd['description']}"

    print(f"Screening {len(candidates)} candidates...\n")

    results = []
    for i, candidate in enumerate(candidates, 1):
        print(f"  [{i}/{len(candidates)}] Scoring {candidate['name']}...")
        result = screen_candidate(jd_text, candidate)
        results.append(result)

    ranked = rank_candidates(results)
    report = format_report(ranked)
    print(report)

    output_path = DATA_DIR / "results.json"
    output_path.write_text(json.dumps(ranked, indent=2))
    print(f"Results saved to {output_path}")


if __name__ == "__main__":
    main()
