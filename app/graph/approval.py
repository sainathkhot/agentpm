from app.graph.state import ProjectState


def approval_node(
    state: ProjectState,
) -> ProjectState:
    """
    Pause the workflow until
    the user approves.
    """

    state.workflow.waiting_for_approval = True

    return state


def approval_router(
    state: ProjectState,
):
    """
    Decide where to go next
    after an approval.
    """

    if state.workflow.approval_status:
        return "approved"

    return "rejected"