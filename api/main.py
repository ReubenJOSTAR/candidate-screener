"""FastAPI app exposing the candidate screening pipeline."""

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agent.scorer import screen_candidate
from agent.ranker import rank_candidates, build_summary

app = FastAPI(
    title="Candidate Screener",
    description="AI-powered candidate screening and ranking via LLM-as-judge",
)


class ScreenRequest(BaseModel):
    """Request body for the /screen endpoint."""
    job_description: str
    candidates: list[dict]


class ScoreDetail(BaseModel):
    """Individual rubric score."""
    score: int
    reasoning: str


class CandidateResult(BaseModel):
    """Scored and ranked candidate."""
    rank: int
    id: str
    name: str
    overall_score: float
    tier: str
    scores: dict


class SummaryResult(BaseModel):
    """Tier counts."""
    shortlist_count: int
    review_count: int
    reject_count: int


class ScreenResponse(BaseModel):
    """Response body for the /screen endpoint."""
    ranked_candidates: list[CandidateResult]
    summary: SummaryResult


@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/screen", response_model=ScreenResponse)
def screen(request: ScreenRequest):
    """Screen and rank candidates against a job description."""
    if not request.candidates:
        raise HTTPException(status_code=400, detail="No candidates provided")

    results = []
    for candidate in request.candidates:
        result = screen_candidate(request.job_description, candidate)
        results.append(result)

    ranked = rank_candidates(results)
    summary = build_summary(ranked)

    return ScreenResponse(
        ranked_candidates=[
            CandidateResult(
                rank=c["rank"],
                id=c["id"],
                name=c["name"],
                overall_score=c["overall_score"],
                tier=c["tier"],
                scores=c["scores"],
            )
            for c in ranked
        ],
        summary=SummaryResult(**summary),
    )
