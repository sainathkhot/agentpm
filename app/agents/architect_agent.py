from app.agents.base_agent import BaseAgent
from app.graph.state import ProjectState
from app.models.state_models import (
    Architecture,
    TechnologyComponent,
    ExternalService,
)

class ArchitectAgent(BaseAgent):
    """
    Generates the technical design
    from the Product Requirements Document.
    """

    def __init__(self):
        super().__init__()

    def generate_architecture(
        self,
        state: ProjectState,
    ):
        prd = state.outputs.prd

        architecture_context = f"""
        Project Overview:
        {prd.overview}

        Core Features:
        {chr(10).join(f"- {feature}" for feature in prd.core_features)}

        Functional Requirements:
        {chr(10).join(f"- {req}" for req in prd.functional_requirements)}
        """

        prompt = f"""
        You are a Senior Software Architect.

        Based on the following Product Requirements Document,
        generate a high-level software architecture.

        Project Context:

        {architecture_context}

        Return ONLY valid JSON.

        Use EXACTLY this JSON schema:

        {{
            "architecture_overview": "",

            "frontend": {{
                "technology": "",
                "description": ""
            }},

            "backend": {{
                "technology": "",
                "description": ""
            }},

            "database": {{
                "technology": "",
                "description": ""
            }},

            "ai_components": [],

            "external_services": [
                {{
                    "service_name": "",
                    "description": ""
                }}
            ]
        }}
        Rules:

        - Follow the JSON schema EXACTLY.
        - frontend must contain ONLY:
        - technology
        - description
        - backend must contain ONLY:
        - technology
        - description
        - database must contain ONLY:
        - technology
        - description
        - external_services must contain ONLY:
        - service_name
        - description
        - Do NOT use keys such as:
        - components
        - services
        - schema
        - name
        - type
        - Keep descriptions to one or two sentences.
        - Recommend practical technologies only.
        - Return ONLY valid JSON.
        """
        response = self.generate(prompt)

        print("\n===== ARCHITECTURE =====\n")
        print(response)

        data = self.llm.parse_json_response(response)

        return Architecture(
            architecture_overview=data["architecture_overview"],
            frontend=TechnologyComponent(**data["frontend"]),
            backend=TechnologyComponent(**data["backend"]),
            database=TechnologyComponent(**data["database"]),
            ai_components=data["ai_components"],
            external_services=[
                ExternalService(**service)
                for service in data["external_services"]
            ],
        )

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:
        architecture = self.generate_architecture(state)

        state.outputs.architecture = architecture

        return state