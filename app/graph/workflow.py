from langgraph.graph import StateGraph, END

from app.graph.state import ProjectState    
from app.graph.router import approval_router
from app.graph.human_node import human_review_node

from app.agents.pm_agent import PMAgent
from app.agents.architect_agent import ArchitectAgent
from app.agents.scrum_agent import ScrumAgent
from app.agents.reviewer_agent import ReviewerAgent
from app.agents.sprint_planner_agent import SprintPlannerAgent



pm = PMAgent()
architect = ArchitectAgent()
scrum = ScrumAgent()
reviewer = ReviewerAgent()
sprint = SprintPlannerAgent()


def pm_node(state: ProjectState):
    state = pm.run(state)
    state.workflow.current_stage = "pm"
    return state


def architect_node(state: ProjectState):
    state = architect.run(state)
    state.workflow.current_stage = "architect"
    return state


def scrum_node(state: ProjectState):
    state = scrum.run(state)
    state.workflow.current_stage = "scrum"
    return state


def reviewer_node(state: ProjectState):
    state = reviewer.run(state)
    state.workflow.current_stage = "reviewer"
    return state


def sprint_node(state: ProjectState):
    state = sprint.run(state)
    state.workflow.current_stage = "sprint"
    return state


builder = StateGraph(ProjectState)

builder.add_node("pm", pm_node)
builder.add_node("architect", architect_node)
builder.add_node("scrum", scrum_node)
builder.add_node("reviewer", reviewer_node)
builder.add_node("sprint", sprint_node)
builder.add_node("human_review", human_review_node)



builder.set_entry_point("pm")

builder.add_edge("pm", "human_review")

builder.add_conditional_edges(
    "human_review",
    approval_router,
    {
        "approved": "architect",
        "rejected": "pm",
    },
)

builder.add_edge("architect", "scrum")
builder.add_edge("scrum", "reviewer")
builder.add_edge("reviewer","sprint")
builder.add_edge("sprint", END)

workflow = builder.compile()