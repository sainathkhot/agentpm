import json
from pathlib import Path

from app.graph.state import ProjectState


PROJECT_DIR = Path("projects")
PROJECT_DIR.mkdir(exist_ok=True)


class ProjectStore:

    @staticmethod
    def save(
        state: ProjectState,
        project_name: str,
    ):

        filepath = PROJECT_DIR / f"{project_name}.json"

        with open(
            filepath,
            "w",
            encoding="utf-8",
        ) as f:

            json.dump(
                state.model_dump(),
                f,
                indent=4,
            )

    @staticmethod
    def load(
        project_name: str,
    ) -> ProjectState:

        filepath = PROJECT_DIR / f"{project_name}.json"

        with open(
            filepath,
            "r",
            encoding="utf-8",
        ) as f:

            data = json.load(f)

        return ProjectState.model_validate(data)

    @staticmethod
    def list_projects():

        return sorted(
            [
                file.stem
                for file in PROJECT_DIR.glob("*.json")
            ]
        )