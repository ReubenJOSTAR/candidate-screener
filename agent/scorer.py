"""LangGraph screening agent that scores candidates across 3 rubrics."""

import json
import os
from typing import Annotated

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel, Field
from tenacity import retry, stop_after_attempt, wait_exponential

from agent.rubrics import SKILL_MATCH, EXPERIENCE_RELEVANCE, COMMUNICATION_CLARITY

load_dotenv()

MODEL = "gpt-4o-mini"
llm = ChatOpenAI(model=MODEL, temperature=0)


class ScreeningState(BaseModel):
    """State schema for the candidate screening graph."""
    job_description: str
    candidate: dict
    formatted_prompt: str = ""
    skill_match: dict = Field(default_factory=dict)
    experience_relevance: dict = Field(default_factory=dict)
    communication_clarity: dict = Field(default_factory=dict)
    overall_score: float = 0.0
    reasoning_summary: str = ""


def format_candidate_profile(candidate: dict) -> str:
    """Format a candidate dict into a readable string for prompts."""
    skills = ", ".join(candidate.get("skills", []))
    return (
        f"Name: {candidate['name']}\n"
        f"Years of Experience: {candidate['years_experience']}\n"
        f"Skills: {skills}\n"
        f"Cover Note: {candidate['cover_note']}\n"
        f"Resume Summary: {candidate['resume_summary']}"
    )


def format_candidate(state: ScreeningState) -> dict:
    """Format candidate profile into prompt-ready string."""
    state.formatted_prompt = format_candidate_profile(state.candidate)
    return {"formatted_prompt": state.formatted_prompt}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _call_rubric(rubric_template: str, jd: str, profile: str) -> dict:
    """Call the LLM with a rubric prompt and parse the JSON response."""
    prompt = rubric_template.format(
        job_description=jd, candidate_profile=profile
    )
    resp = llm.invoke(prompt)
    raw = resp.content.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(raw)


def score_skill_match(state: ScreeningState) -> dict:
    """Score candidate on skill match rubric."""
    result = _call_rubric(
        SKILL_MATCH, state.job_description, state.formatted_prompt
    )
    return {"skill_match": result}


def score_experience(state: ScreeningState) -> dict:
    """Score candidate on experience relevance rubric."""
    result = _call_rubric(
        EXPERIENCE_RELEVANCE, state.job_description, state.formatted_prompt
    )
    return {"experience_relevance": result}


def score_communication(state: ScreeningState) -> dict:
    """Score candidate on communication clarity rubric."""
    result = _call_rubric(
        COMMUNICATION_CLARITY, state.job_description, state.formatted_prompt
    )
    return {"communication_clarity": result}


def aggregate(state: ScreeningState) -> dict:
    """Compute weighted overall score from all rubric scores."""
    sm = state.skill_match.get("score", 0)
    er = state.experience_relevance.get("score", 0)
    cc = state.communication_clarity.get("score", 0)
    overall = sm * 0.4 + er * 0.35 + cc * 0.25
    summary = (
        f"Skill: {sm}/10, Experience: {er}/10, Communication: {cc}/10"
    )
    return {
        "overall_score": round(overall, 2),
        "reasoning_summary": summary,
    }


def build_screening_graph() -> StateGraph:
    """Construct the LangGraph screening pipeline."""
    graph = StateGraph(ScreeningState)
    graph.add_node("format_candidate", format_candidate)
    graph.add_node("score_skill_match", score_skill_match)
    graph.add_node("score_experience", score_experience)
    graph.add_node("score_communication", score_communication)
    graph.add_node("aggregate", aggregate)

    graph.add_edge(START, "format_candidate")
    graph.add_edge("format_candidate", "score_skill_match")
    graph.add_edge("score_skill_match", "score_experience")
    graph.add_edge("score_experience", "score_communication")
    graph.add_edge("score_communication", "aggregate")
    graph.add_edge("aggregate", END)

    return graph.compile()


def screen_candidate(job_description: str, candidate: dict) -> dict:
    """Run the full screening pipeline for one candidate."""
    graph = build_screening_graph()
    result = graph.invoke(
        {"job_description": job_description, "candidate": candidate}
    )
    return {
        "id": candidate["id"],
        "name": candidate["name"],
        "overall_score": result["overall_score"],
        "scores": {
            "skill_match": result["skill_match"],
            "experience_relevance": result["experience_relevance"],
            "communication_clarity": result["communication_clarity"],
        },
        "reasoning_summary": result["reasoning_summary"],
    }
