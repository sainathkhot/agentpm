from typing import List

from pydantic import BaseModel, Field

from app.models.state_models import (
    ClarificationItem,
    GeneratedOutputs,
    ProjectContext,
    WorkflowMetadata,
)


class ProjectState(BaseModel):
    idea: str = ""

    clarifications: List[ClarificationItem] = Field(default_factory=list)

    context: ProjectContext = Field(default_factory=ProjectContext)

    outputs: GeneratedOutputs = Field(default_factory=GeneratedOutputs)

    workflow: WorkflowMetadata = Field(default_factory=WorkflowMetadata)