import json
from app.agents.base_agent import BaseAgent
from app.graph.state import ProjectState
from app.models.state_models import (
    RequirementAnalysis,
    ClarificationItem,
)


class DiscoveryAgent(BaseAgent):
    """
    First AI agent in AgentPM.

    Responsible for:
    - analyzing the user's initial idea
    - identifying missing requirements
    - generating clarification questions
    - updating the shared ProjectState
    """

    def __init__(self):
        super().__init__()

    def analyze_requirements(
        self,
        state: ProjectState,
    ) -> RequirementAnalysis:
        """
        Analyze the user's idea and determine
        which important project details are missing.
        """

        idea = state.idea.lower()

        missing_fields = []

        # Check if platform is mentioned
        if (
            "react" not in idea
            and "web" not in idea
            and "mobile" not in idea
        ):
            missing_fields.append("platform")

        # Check if target users are mentioned
        if (
            "student" not in idea
            and "teacher" not in idea
            and "developer" not in idea
        ):
            missing_fields.append("target_users")

        # Check if scope is mentioned
        if (
            "mvp" not in idea
            and "prototype" not in idea
        ):
            missing_fields.append("scope")

        confidence = 1 - (len(missing_fields) / 3)

        return RequirementAnalysis(
            missing_fields=missing_fields,
            confidence_score=round(confidence, 2),
        )

    def generate_questions(
        self,
        state: ProjectState,
        analysis: RequirementAnalysis,
    ):
        """
        Generate clarification questions using the LLM.
        """

        prompt = f"""
        You are a Senior Product Manager.

        A user has provided the following software idea:

        {state.idea}

        The following information is missing:

        {", ".join(analysis.missing_fields)}

        Generate exactly ONE clarification question for each missing item.

        Return ONLY a valid JSON array.

        Example:

        [
            {{
                "question": "Who are the target users?"
            }},
            {{
                "question": "Is this an MVP or a complete product?"
            }}
        ]

        Rules:

        - Return ONLY JSON.
        - No markdown.
        - No explanations.
        - No code fences.
        - No extra text.
        """

        response = self.generate(prompt)

        print("\n===== RAW MODEL RESPONSE =====\n")
        print(response)

        data = self.llm.parse_json_response(response)

        questions = []

        for item in data:
            questions.append(
                ClarificationItem(
                    question=item["question"]
                )
            )

        return questions

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:
        """
        Execute the complete Discovery workflow.
        """

        analysis = self.analyze_requirements(state)

        questions = self.generate_questions(
            state,
            analysis,
        )

        state.clarifications = questions

        state.workflow.confidence_score = (
            analysis.confidence_score
        )

        return state