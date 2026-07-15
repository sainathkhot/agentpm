from app.graph.workflow import workflow
from app.graph.state import ProjectState


class WorkflowService:

    @staticmethod
    def generate(
        project_name: str,
        idea: str,
    ) -> ProjectState:

        state = ProjectState(
            idea=idea,
        )

        state.context.project_name = project_name

        config = {
            "configurable": {
                "thread_id": project_name,
            }
        }

        result = workflow.invoke(
            state,
            config=config,
        )

        return ProjectState.model_validate(result)