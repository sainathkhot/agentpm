from app.agents.pm_agent import PMAgent
from app.agents.architect_agent import ArchitectAgent
from app.agents.scrum_agent import ScrumAgent
from app.agents.reviewer_agent import ReviewerAgent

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

    pm_agent = PMAgent()
    updated_state = pm_agent.run(state)

    architect_agent = ArchitectAgent()
    updated_state = architect_agent.run(updated_state)

    scrum_agent = ScrumAgent()
    updated_state = scrum_agent.run(updated_state)

    reviewer_agent = ReviewerAgent()
    updated_state = reviewer_agent.run(updated_state)

    print("\n===== GENERATED EPICS =====\n")
    for epic in updated_state.outputs.epics:
        print(epic)

    print("\n===== GENERATED USER STORIES =====\n")
    for story in updated_state.outputs.user_stories:
        print(story)

    print("\n===== REVIEW =====\n")
    print(updated_state.outputs.review)


if __name__ == "__main__":
    main()