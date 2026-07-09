from app.models.state_models import HumanReview


class HumanReviewService:

    def review(self):

        print("\n========== HUMAN REVIEW ==========\n")

        print("Approve the generated PRD?")

        choice = input("(y/n): ").strip().lower()

        if choice == "y":

            return HumanReview(
                approved=True,
                feedback="Approved",
            )

        feedback = input(
            "\nEnter feedback for the PM Agent:\n"
        )

        return HumanReview(
            approved=False,
            feedback=feedback,
        )