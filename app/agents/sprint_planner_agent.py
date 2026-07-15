from app.agents.base_agent import BaseAgent
from app.graph.state import ProjectState
from app.models.state_models import Sprint


class SprintPlannerAgent(BaseAgent):
    """
    Generates a sprint plan from the
    generated user stories.
    """

    def __init__(self):
        super().__init__()

    def generate_sprint_plan(
        self,
        state: ProjectState,
    ):
        stories = state.outputs.user_stories

        story_text = "\n".join(
            f"- {story.id}: {story.title} ({story.story_points} SP)"
            for story in stories
        )

        prompt = f"""
You are an experienced Agile Scrum Master.

Project User Stories

{story_text}

Return ONLY valid JSON.

{{
    "sprints":[
        {{
            "sprint_number":1,
            "goal":"",
            "user_story_ids":[]
        }}
    ]
}}

Rules

- Generate 2 or 3 sprints.
- Every user story MUST appear exactly once.
- Sprint numbers must start at 1.
- goal should be short.
- user_story_ids must reference the IDs exactly.
- Return ONLY JSON.
"""

        response = self.generate(prompt)

        print("\n===== SPRINT PLAN =====\n")
        print(response)

        return self.llm.parse_json_response(response)

    def build_sprint(
        self,
        data,
    ):
        return Sprint(

            sprint_number=int(
                data.get(
                    "sprint_number",
                    1,
                )
            ),

            goal=data.get(
                "goal",
                "",
            ),

            user_story_ids=data.get(
                "user_story_ids",
                [],
            ),
        )

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:
        print("\n===== ENTERED SPRINT AGENT =====\n")
        sprint_data = self.generate_sprint_plan(state)

        sprints = []

        for sprint in sprint_data.get("sprints", []):

            sprints.append(

                self.build_sprint(
                    sprint
                )

            )

        state.outputs.sprint_plan = sprints
        print("\n===== FINISHED SPRINT AGENT =====\n")
        return state