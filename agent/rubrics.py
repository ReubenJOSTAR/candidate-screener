"""Scoring rubric prompt templates for candidate evaluation."""

RUBRIC_PREAMBLE = (
    "You are an expert hiring evaluator. Score the candidate based on the rubric below. "
    "Return ONLY valid JSON: {{\"score\": <0-10>, \"reasoning\": \"<one sentence>\"}}. "
    "No markdown, no backticks, no preamble.\n\n"
)

SKILL_MATCH = (
    RUBRIC_PREAMBLE
    + "RUBRIC: Skill Match\n"
    "Score how well the candidate's skills match the job requirements.\n"
    "10 = strong match across all required and nice-to-have skills.\n"
    "0 = no meaningful overlap between candidate skills and job requirements.\n\n"
    "JOB DESCRIPTION:\n{job_description}\n\n"
    "CANDIDATE PROFILE:\n{candidate_profile}\n"
)

EXPERIENCE_RELEVANCE = (
    RUBRIC_PREAMBLE
    + "RUBRIC: Experience Relevance\n"
    "Score how relevant the candidate's experience level and background is to this role.\n"
    "10 = directly relevant experience at the right seniority level.\n"
    "0 = entirely unrelated background or significant seniority mismatch.\n\n"
    "JOB DESCRIPTION:\n{job_description}\n\n"
    "CANDIDATE PROFILE:\n{candidate_profile}\n"
)

COMMUNICATION_CLARITY = (
    RUBRIC_PREAMBLE
    + "RUBRIC: Communication Clarity\n"
    "Score the quality of the candidate's written communication based on their cover note.\n"
    "10 = clear, specific, confident, tailored to the role.\n"
    "0 = vague, generic, poorly written, or shows no understanding of the role.\n\n"
    "JOB DESCRIPTION:\n{job_description}\n\n"
    "CANDIDATE PROFILE:\n{candidate_profile}\n"
)

RUBRICS = {
    "skill_match": SKILL_MATCH,
    "experience_relevance": EXPERIENCE_RELEVANCE,
    "communication_clarity": COMMUNICATION_CLARITY,
}
