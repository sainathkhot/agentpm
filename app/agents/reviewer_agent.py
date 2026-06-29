from app.agents.base_agent import BaseAgent
from app.graph.state import ProjectState
from app.models.state_models import ReviewReport


class ReviewerAgent(BaseAgent):
    """
    Reviews the generated project artifacts and
    provides improvement suggestions.
    """

    def __init__(self):
        super().__init__()

    def generate_review(
        self,
        state: ProjectState,
    ):
        prd = state.outputs.prd
        architecture = state.outputs.architecture
        epics = state.outputs.epics
        stories = state.outputs.user_stories

        epic_text = "\n".join(
            f"- {epic.name}: {epic.description}"
            for epic in epics
        )

        story_text = "\n".join(
            f"- {story.title} ({story.epic})"
            for story in stories
        )

        prompt = f"""
You are a Senior Software Engineering Manager.

Review the generated software planning artifacts.

PROJECT

Overview:
{prd.overview}

Problem:
{prd.problem_statement}

Architecture:
{architecture.architecture_overview}

Epics:
{epic_text}

User Stories:
{story_text}

Return ONLY valid JSON.

{{
    "overall_score":0,
    "strengths":[],
    "weaknesses":[],
    "recommendations":[]
}}

Rules

- Score between 1 and 10.
- Give exactly 4 strengths.
- Give exactly 4 weaknesses.
- Give exactly 4 recommendations.
- Do NOT invent new features.
- Only evaluate consistency and completeness.
- Return ONLY JSON.
"""

        response = self.generate(prompt)

        print("\n===== REVIEW =====\n")
        print(response)

        return self.llm.parse_json_response(response)

    def build_review(
        self,
        data,
    ):
        score = data.get("overall_score", 7)

        try:
            score = float(score)
        except (ValueError, TypeError):
            score = 7.0

        return ReviewReport(
            overall_score=score,
            strengths=data.get("strengths", []),
            weaknesses=data.get("weaknesses", []),
            recommendations=data.get("recommendations", []),
        )

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:

        review_data = self.generate_review(state)

        review = self.build_review(review_data)

        state.outputs.review = review

        return state