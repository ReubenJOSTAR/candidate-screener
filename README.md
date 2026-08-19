# Candidate Screener Agent

AI-powered candidate screening pipeline that scores applicants across structured rubrics using LLM-as-judge, ranks them, and serves results via a FastAPI endpoint.

Built as a portfolio project demonstrating AI-assisted hiring automation.

## Problem

Manual CV screening doesn't scale. Recruiters spend 7 seconds per resume on average, leading to inconsistent evaluations and qualified candidates slipping through.

Keyword matching (the most common automation) is brittle — it misses candidates who describe skills differently and over-indexes on resume formatting. Rubric-based LLM-as-judge evaluation scores candidates on structured dimensions (skill fit, experience relevance, communication quality), producing consistent, explainable rankings with reasoning attached to every score.

## Architecture

```
JD + 10 Candidates
       │
       ▼
┌──────────────────────────────────┐
│       LangGraph Agent            │
│                                  │
│  format_candidate                │
│       │                          │
│       ▼                          │
│  score_skill_match    (rubric 1) │
│       │                          │
│       ▼                          │
│  score_experience     (rubric 2) │
│       │                          │
│       ▼                          │
│  score_communication  (rubric 3) │
│       │                          │
│       ▼                          │
│  aggregate (weighted score)      │
└──────────────┬───────────────────┘
               │
               ▼
        Ranker Module
        (sort → tier → report)
               │
               ▼
      FastAPI POST /screen
```

Each candidate flows through 5 graph nodes sequentially. The scorer calls `gpt-4o-mini` once per rubric per candidate (30 LLM calls for 10 candidates). Every call is wrapped in a retry decorator with exponential backoff.

## Rubric Design

Three rubrics, weighted by hiring signal strength:

| Rubric | Weight | Rationale |
|--------|--------|-----------|
| **Skill Match** | 40% | Technical fit is the strongest filter — wrong skills waste interview time |
| **Experience Relevance** | 35% | Seniority and domain experience predict ramp-up speed |
| **Communication Clarity** | 25% | Written communication in the cover note signals stakeholder-readiness |

The weights reflect a typical B2B SaaS hiring priority: skills first, then experience depth, then soft signals. These are configurable in `agent/scorer.py`.

## Results

Actual output from `python run.py` against 10 synthetic candidates for a Senior Product Manager — B2B SaaS role:

```
──────────────────────────────────────────────────
RANK 1 — Alice Johnson | Score: 10.0/10 | SHORTLIST
──────────────────────────────────────────────────
  skill_match                  10/10  "Strong match across all required and nice-to-have skills"
  experience_relevance         10/10  "8 years directly relevant B2B SaaS PM experience"
  communication_clarity        10/10  "Clear, specific, confidently tailored to the role"

RANK 2 — Michael Thompson | Score: 8.7/10 | SHORTLIST
  skill_match                   8/10  "Strong B2B SaaS and Agile, missing PM tool specifics"
  experience_relevance         10/10  "10 years directly relevant, exceeds requirements"
  communication_clarity         8/10  "Clear and specific, could be more role-tailored"

RANK 3 — Sophia Williams | Score: 7.35/10 | SHORTLIST
  skill_match                   7/10  "Relevant B2B SaaS and Agile, missing some tools"
  experience_relevance          8/10  "6 years relevant, lower end of range"
  communication_clarity         7/10  "Clear about experience, lacks company-specific detail"

RANK 4 — David Brown | Score: 4.75/10 | REVIEW
RANK 5 — Joshua Martinez | Score: 4.75/10 | REVIEW
RANK 6 — Emily Garcia | Score: 3.25/10 | REJECT
RANK 7 — Olivia Lee | Score: 2.25/10 | REJECT
RANK 8 — Daniel Kim | Score: 2.0/10 | REJECT
RANK 9 — Laura Nguyen | Score: 0.5/10 | REJECT
RANK 10 — James Smith | Score: 0.5/10 | REJECT

──────────────────────────────────────────────────
SUMMARY
──────────────────────────────────────────────────
  Shortlist (≥7.0):  3 candidates
  Review (4.0-6.9):  2 candidates
  Reject (<4.0):     5 candidates
```

**Borderline callout:** David Brown and Joshua Martinez both scored 4.75 — firmly in the "review" tier. Both had relevant Agile experience but lacked direct B2B SaaS PM backgrounds. The rubric breakdown shows their skill match (5/10) and communication (4/10) dragged down otherwise passable experience scores. A human reviewer could decide whether their adjacent experience warrants an interview.

## Setup

```bash
cd candidate-screener
pip install -r requirements.txt
cp .env.example .env
# Add your OpenAI API key to .env
```

### Generate synthetic data

```bash
python data/generate_candidates.py
```

### Run CLI screening

```bash
python run.py
```

### Start the API

```bash
uvicorn api.main:app --reload
```

## API Usage

**Health check:**

```bash
curl http://localhost:8000/health
```

**Screen candidates:**

```bash
curl -X POST http://localhost:8000/screen \
  -H "Content-Type: application/json" \
  -d '{
    "job_description": "Senior Product Manager — B2B SaaS. 6-8 years experience. Required: Agile, stakeholder management, data-driven decision making.",
    "candidates": [
      {
        "id": "candidate_01",
        "name": "Alice Johnson",
        "years_experience": 8,
        "skills": ["Product Strategy", "Agile", "Data Analysis", "Stakeholder Management"],
        "cover_note": "I bring 8 years of B2B SaaS product management experience with a track record of shipping products that drive ARR growth.",
        "resume_summary": "Senior PM at two B2B SaaS companies. Led cross-functional teams of 12+. Grew product line revenue 40% YoY."
      }
    ]
  }'
```

**Response:**

```json
{
  "ranked_candidates": [
    {
      "rank": 1,
      "id": "candidate_01",
      "name": "Alice Johnson",
      "overall_score": 9.5,
      "tier": "shortlist",
      "scores": {
        "skill_match": {"score": 9, "reasoning": "Strong match across required skills"},
        "experience_relevance": {"score": 10, "reasoning": "Directly relevant at right level"},
        "communication_clarity": {"score": 10, "reasoning": "Clear, specific, role-tailored"}
      }
    }
  ],
  "summary": {
    "shortlist_count": 1,
    "review_count": 0,
    "reject_count": 0
  }
}
```

## What's Next

- **Resume parsing** — PDF/DOCX → structured candidate profile using document extraction
- **Async batch processing** — process 100+ candidates concurrently with async LLM calls
- **Human-in-the-loop feedback** — recruiter overrides recalibrate rubric weights over time
- **Custom rubric builder** — let hiring managers define role-specific scoring criteria
- **Interview question generation** — auto-generate targeted questions from rubric gaps

## Tech Stack

- Python 3.11+ / LangGraph / LangChain-OpenAI
- FastAPI / Uvicorn / Pydantic v2
- OpenAI `gpt-4o-mini` for all scoring calls
- Tenacity for retry logic with exponential backoff
