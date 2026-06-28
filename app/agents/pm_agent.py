from urllib import response

from app.agents.base_agent import BaseAgent
from app.graph import state
from app.graph import state
from app.graph.state import ProjectState
from app.models.state_models import (
    PRD,
    Requirement,
)


class PMAgent(BaseAgent):
    """
    Product Manager Agent.

    Responsible for generating a structured
    Product Requirements Document (PRD)
    from the discovered project context.
    """

    def __init__(self):
        super().__init__()

    def generate_product_basics(
        self,
        state: ProjectState,
    ):

        clarification_text = ""

        for item in state.clarifications:
            clarification_text += (
                f"Question: {item.question}\n"
                f"Answer: {item.answer}\n\n"
            )

        prompt = f"""
        You are a Product Manager.

        Project Idea:

        {state.idea}

        Clarifications:

        {clarification_text}

        Generate ONLY this JSON:

        {{
            "overview": "",
            "problem_statement": ""
        }}

        Rules:

        Return only JSON.
        No markdown.
        No explanation.
        """

        response = self.generate(prompt)

        print("\n===== PRODUCT BASICS =====\n")
        print(response)
        return self.llm.parse_json_response(response)

    def generate_product_definition(
    self,
    state: ProjectState,
    ):
        clarification_text = ""

        for item in state.clarifications:
            clarification_text += (
                f"Question: {item.question}\n"
                f"Answer: {item.answer}\n\n"
            )

        prompt = f"""
        You are a Product Manager.

        Project Idea:

        {state.idea}

        Clarifications:

        {clarification_text}

        Generate ONLY valid JSON.

        Return this structure:

        {{
            "goals": [],
            "user_personas": [],
            "core_features": []
        }}

        Rules:

        - 3 to 5 goals
        - 2 to 3 user persona types.
            Example:
            [
                "College Students",
                "Faculty Members"
            ]
            Do not generate fictional names or biographies.
        - Generate 5 to 8 core features.
        Only include features that are directly supported by the project idea and clarification answers.
        Do not invent advanced functionality that was not requested.
        Do not include future enhancements.
        - Return ONLY JSON.
        """

        response = self.generate(prompt)

        print("\n===== PRODUCT DEFINITION =====\n")
        print(response)

        return self.llm.parse_json_response(response)
    
    def generate_requirements(
    self,
    state: ProjectState,
    ):
        clarification_text = ""

        for item in state.clarifications:
            clarification_text += (
                f"Question: {item.question}\n"
                f"Answer: {item.answer}\n\n"
            )
        prompt = f"""
        Project Idea:

        {state.idea}

        Return ONLY valid JSON.

        {{
            "functional_requirements": [],
            "non_functional_requirements": []
        }}
        """

        response = self.generate(prompt)

        print("\n===== REQUIREMENTS =====\n")
        print(response)

        data = self.llm.parse_json_response(response)

        return data

    def build_requirement(self, data, index: int) -> Requirement:
        """
        Normalize different LLM requirement formats into our Requirement model.
        """

        # Case 1: Plain string
        if isinstance(data, str):
            return Requirement(
                id=f"REQ-{index}",
                description=data,
            )

        # Case 2: Dictionary
        return Requirement(
            id=data.get("id", data.get("name", f"REQ-{index}")),
            description=data["description"],
        )

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:
        """
        Execute the PM Agent.
        """
        basics = self.generate_product_basics(state)

        definition = self.generate_product_definition(state)

        requirements = self.generate_requirements(state)

        prd = PRD(
            overview=basics["overview"],
            problem_statement=basics["problem_statement"],
            goals=definition["goals"],
            user_personas=definition["user_personas"],
            core_features=definition["core_features"],
            functional_requirements=[
                self.build_requirement(req, i)
                for i, req in enumerate(
                    requirements["functional_requirements"],
                    start=1,
                )
            ],

            non_functional_requirements=[
                self.build_requirement(req, i)
                for i, req in enumerate(
                    requirements["non_functional_requirements"],
                    start=1,
                )
            ],
        )

        state.outputs.prd = prd

        return state
