from app.graph.state import ProjectState


class MarkdownExporter:

    @staticmethod
    def export_prd(state: ProjectState) -> str:

        prd = state.outputs.prd

        md = f"""# Product Requirements Document

## Overview
{prd.overview}

## Problem Statement
{prd.problem_statement}

## Goals
"""

        for goal in prd.goals:
            md += f"- {goal}\n"

        md += "\n## User Personas\n"

        for persona in prd.user_personas:
            md += f"- {persona}\n"

        md += "\n## Core Features\n"

        for feature in prd.core_features:
            md += f"- {feature}\n"

        md += "\n## Functional Requirements\n"

        for req in prd.functional_requirements:
            md += f"- {req.description}\n"

        md += "\n## Non Functional Requirements\n"

        for req in prd.non_functional_requirements:
            md += f"- {req.description}\n"

        return md

    @staticmethod
    def export_architecture(state: ProjectState) -> str:

        arch = state.outputs.architecture

        print("===== DEBUG ARCHITECTURE =====")
        print(arch)
        print("==============================")

        md = f"""# Architecture

    ## Overview

    {arch.architecture_overview}

    ## Frontend

    Technology: {arch.frontend.technology}

    {arch.frontend.description}

    ## Backend

    Technology: {arch.backend.technology}

    {arch.backend.description}

    ## Database

    Technology: {arch.database.technology}

    {arch.database.description}

    ## AI Components
    """

        for item in arch.ai_components:
            md += f"- {item}\n"

        md += "\n## External Services\n"

        for service in arch.external_services:
            md += f"- **{service.service_name}** : {service.description}\n"

        return md

    @staticmethod
    def export_api(state: ProjectState) -> str:

        api = state.outputs.api_design

        md = "# API Design\n\n"

        for endpoint in api.endpoints:

            md += f"""## {endpoint.method} {endpoint.path}

{endpoint.description}

"""

        return md

    @staticmethod
    def export_stories(state: ProjectState) -> str:

        md = "# User Stories\n\n"

        for story in state.outputs.user_stories:

            md += f"""## {story.id}

### {story.title}

{story.description}

Priority: {story.priority}

Story Points: {story.story_points}

Acceptance Criteria

"""

            for item in story.acceptance_criteria:
                md += f"- {item}\n"

            md += "\n"

        return md

    @staticmethod
    def export_sprints(state: ProjectState) -> str:

        # Create a lookup from story ID -> UserStory object
        story_lookup = {
            story.id: story
            for story in state.outputs.user_stories
        }

        md = "# Sprint Plan\n\n"

        for sprint in state.outputs.sprint_plan:

            md += f"## Sprint {sprint.sprint_number}\n\n"

            md += f"**Goal**\n\n{sprint.goal}\n\n"

            md += "**User Stories**\n\n"

            for story_id in sprint.user_story_ids:

                story = story_lookup.get(story_id)

                if story:

                    md += (
                        f"- **{story.id}** — "
                        f"{story.title} "
                        f"({story.story_points} SP)\n"
                    )

                else:

                    md += f"- {story_id}\n"

            md += "\n---\n\n"

        return md

    @staticmethod
    def export_database_sql(state: ProjectState) -> str:

        sql = "-- Database Schema\n\n"

        for table in state.outputs.database_schema.tables:

            sql += f"CREATE TABLE {table.name} (\n"

            cols = []

            for col in table.columns:

                line = f"    {col.name} {col.type}"

                if not col.nullable:
                    line += " NOT NULL"

                cols.append(line)

            pk = table.primary_key

            if isinstance(pk, list):
                pk = ", ".join(pk)

            cols.append(f"    PRIMARY KEY ({pk})")

            for fk in table.foreign_keys:

                cols.append(
                    f"    FOREIGN KEY ({fk.column}) REFERENCES {fk.table}({fk.column})"
                )

            sql += ",\n".join(cols)

            sql += "\n);\n\n"

        return sql