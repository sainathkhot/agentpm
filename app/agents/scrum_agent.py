from app.agents.base_agent import BaseAgent
from app.graph.state import ProjectState
from app.models.state_models import (
    Epic,
    UserStory,
)


class ScrumAgent(BaseAgent):
    """
    Scrum Agent

    Responsibilities

    1. Generate Epics
    2. Generate User Stories
    3. Store Pydantic models
    """

    def __init__(self):
        super().__init__()

    # -------------------------------------------------
    # EPICS
    # -------------------------------------------------

    def generate_epics(
        self,
        state: ProjectState,
    ):

        prd = state.outputs.prd

        prompt = f"""
You are an experienced Scrum Master.

Project Overview:
{prd.overview}

Core Features:
{chr(10).join(f"- {feature}" for feature in prd.core_features)}

Return ONLY valid JSON.

{{
    "epics":[
        {{
            "name":"",
            "description":""
        }}
    ]
}}

Rules:

- Generate EXACTLY 4 epics.
- Each epic represents one major feature area.
- Description under 20 words.
- Return ONLY JSON.
"""

        response = self.generate(prompt)

        print("\n===== EPICS =====\n")
        print(response)

        return self.llm.parse_json_response(response)

    # -------------------------------------------------
    # BUILD EPIC
    # -------------------------------------------------

    def build_epic(
        self,
        data,
    ):

        return Epic(

            name=data.get(
                "name",
                data.get(
                    "title",
                    "Untitled Epic",
                ),
            ),

            description=data.get(
                "description",
                "",
            ),

        )

    # -------------------------------------------------
    # USER STORIES
    # -------------------------------------------------

    def generate_user_stories(
        self,
        epics: list[Epic],
    ):

        epic_text = "\n".join(
            f"- {epic.name}: {epic.description}"
            for epic in epics
        )

        prompt = f"""
You are an experienced Scrum Master.

Project Epics

{epic_text}

Return ONLY valid JSON.

{{
    "user_stories":[
        {{
            "id":"US-1",
            "title":"",
            "description":"",
            "acceptance_criteria":[],
            "priority":"Medium",
            "story_points":3,
            "epic":""
        }}
    ]
}}

Rules

- Generate EXACTLY ONE user story for EACH epic.
- Total stories must be EXACTLY 4.
- Every story MUST belong to one of the given epics.
- epic field MUST exactly match one epic name.
- acceptance_criteria must contain EXACTLY 3 strings.
- priority must be Low, Medium or High.
- story_points must be integer.
- Description under 20 words.
- Return ONLY JSON.
"""
        response = self.generate(prompt)

        print("\n===== USER STORIES =====\n")
        print(response)

        return self.llm.parse_json_response(response)
    
    # -------------------------------------------------
    # BUILD USER STORY
    # -------------------------------------------------

    def build_user_story(
        self,
        data,
        index,
        epic_name,
    ):

        if isinstance(data, str):

            return UserStory(
                id=f"US-{index}",
                title=data,
                description=data,
                acceptance_criteria=[],
                priority="Medium",
                story_points=3,
                epic=epic_name,
            )

        acceptance = (
            data.get("acceptance_criteria")
            or data.get("criteria")
            or []
        )

        if isinstance(acceptance, str):
            acceptance = [acceptance]

        points = data.get(
            "story_points",
            data.get(
                "points",
                3,
            ),
        )

        try:
            points = int(points)
        except (ValueError, TypeError):
            points = 3

        return UserStory(

            id=str(
                data.get(
                    "id",
                    f"US-{index}",
                )
            ),

            title=data.get(
                "title",
                data.get(
                    "name",
                    "Untitled Story",
                ),
            ),

            description=data.get(
                "description",
                data.get(
                    "story",
                    "",
                ),
            ),

            acceptance_criteria=acceptance,

            priority=data.get(
                "priority",
                "Medium",
            ),

            story_points=points,

            epic=data.get(
                "epic",
                epic_name,
            ),
        )

    # -------------------------------------------------
    # RUN
    # -------------------------------------------------

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:

        # ==========================================
        # STEP 1 : EPICS
        # ==========================================

        epic_data = self.generate_epics(state)

        epics = []

        for item in epic_data.get("epics", []):

            epics.append(
                self.build_epic(item)
            )

        state.outputs.epics = epics

        print("\n===== GENERATED EPICS =====\n")

        for epic in epics:
            print(epic)

        # ==========================================
        # STEP 2 : USER STORIES (ONE LLM CALL)
        # ==========================================

        story_data = self.generate_user_stories(epics)

        stories = []

        for index, story in enumerate(
            story_data.get("user_stories", []),
            start=1,
        ):

            stories.append(

                self.build_user_story(
                    story,
                    index,
                    story.get(
                        "epic",
                        "",
                    ),
                )

            )

        state.outputs.user_stories = stories

        print("\n===== GENERATED USER STORIES =====\n")

        for story in stories:
            print(story)

        return state