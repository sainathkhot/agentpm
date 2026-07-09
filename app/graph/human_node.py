from app.graph.state import ProjectState

from app.human.human_review import HumanReviewService


service = HumanReviewService()


def human_review_node(
    state: ProjectState,
):

    review = service.review()

    state.outputs.human_review = review

    return state