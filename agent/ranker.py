"""Rank screened candidates and produce formatted reports."""


def _assign_tier(score: float) -> str:
    """Map overall score to a tier label."""
    if score >= 7.0:
        return "shortlist"
    if score >= 4.0:
        return "review"
    return "reject"


def rank_candidates(results: list[dict]) -> list[dict]:
    """Sort candidates by overall_score descending and assign rank + tier."""
    sorted_results = sorted(results, key=lambda r: r["overall_score"], reverse=True)
    for i, candidate in enumerate(sorted_results, start=1):
        candidate["rank"] = i
        candidate["tier"] = _assign_tier(candidate["overall_score"])
    return sorted_results


def format_report(ranked: list[dict]) -> str:
    """Produce a formatted console report from ranked candidates."""
    lines = []
    divider = "─" * 50

    for c in ranked:
        tier_label = c["tier"].upper()
        lines.append(f"\n{divider}")
        lines.append(
            f"RANK {c['rank']} — {c['name']} | "
            f"Score: {c['overall_score']}/10 | {tier_label}"
        )
        lines.append(divider)

        scores = c["scores"]
        for rubric_key, label in [
            ("skill_match", "skill_match"),
            ("experience_relevance", "experience_relevance"),
            ("communication_clarity", "communication_clarity"),
        ]:
            s = scores[rubric_key]
            lines.append(
                f"  {label:<28} {s['score']:>2}/10  "
                f"\"{s['reasoning']}\""
            )

    shortlist = sum(1 for c in ranked if c["tier"] == "shortlist")
    review = sum(1 for c in ranked if c["tier"] == "review")
    reject = sum(1 for c in ranked if c["tier"] == "reject")

    lines.append(f"\n{divider}")
    lines.append("SUMMARY")
    lines.append(divider)
    lines.append(f"  Shortlist (≥7.0):  {shortlist} candidates")
    lines.append(f"  Review (4.0-6.9):  {review} candidates")
    lines.append(f"  Reject (<4.0):     {reject} candidates")
    lines.append("")

    return "\n".join(lines)


def build_summary(ranked: list[dict]) -> dict:
    """Build summary counts for API response."""
    return {
        "shortlist_count": sum(1 for c in ranked if c["tier"] == "shortlist"),
        "review_count": sum(1 for c in ranked if c["tier"] == "review"),
        "reject_count": sum(1 for c in ranked if c["tier"] == "reject"),
    }
