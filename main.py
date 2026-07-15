# from app.agents.pm_agent import PMAgent
# from app.agents.architect_agent import ArchitectAgent
# from app.agents.scrum_agent import ScrumAgent
# from app.agents.reviewer_agent import ReviewerAgent
# from app.agents.sprint_planner_agent import SprintPlannerAgent
from app.graph.workflow import workflow

from app.graph.state import ProjectState
from app.models.state_models import ClarificationItem


def main():

    state = ProjectState(
        idea="Build a React Todo app"
    )

    state.clarifications = [
        ClarificationItem(
            question="Who are the users?",
            answer="College students"
        ),
        ClarificationItem(
            question="MVP or Full Product?",
            answer="MVP"
        )
    ]

    # pm_agent = PMAgent()
    # updated_state = pm_agent.run(state)

    # architect_agent = ArchitectAgent()
    # updated_state = architect_agent.run(updated_state)

    # scrum_agent = ScrumAgent()
    # updated_state = scrum_agent.run(updated_state)

    # reviewer_agent = ReviewerAgent()
    # updated_state = reviewer_agent.run(updated_state)

    # sprint_agent = SprintPlannerAgent()
    # updated_state = sprint_agent.run(updated_state)

    config = {
        "configurable": {
            "thread_id": "project_001",
        }
    }

    result = workflow.invoke(
        state,
        config=config,
    )

    print(type(result))

    updated_state = ProjectState.model_validate(result)
    from app.storage.project_store import ProjectStore

    ProjectStore.save(
        updated_state,
        "todo_app",
    )
    
    print("\n===== GENERATED EPICS =====\n")
    for epic in updated_state.outputs.epics:
        print(epic)

    print("\n===== GENERATED USER STORIES =====\n")
    for story in updated_state.outputs.user_stories:
        print(story)

    print("\n===== REVIEW =====\n")
    print(updated_state.outputs.review)

    print("\n===== DATABASE =====\n")
    print(updated_state.outputs.database_schema)

    print("\n===== API =====\n")
    print(updated_state.outputs.api_design)

    print("\n===== SPRINT PLAN =====\n")

    for sprint in updated_state.outputs.sprint_plan:
        print(sprint)


if __name__ == "__main__":
    main()