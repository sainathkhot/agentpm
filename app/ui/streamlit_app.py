import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]

if str(ROOT) not in sys.path:
    sys.path.append(str(ROOT))

import streamlit as st

from app.services.workflow_service import WorkflowService
from app.storage.project_store import ProjectStore
from app.exporters.markdown_exporter import MarkdownExporter

if "state" not in st.session_state:

    st.session_state["state"] = None

st.set_page_config(
    page_title="AgentPM",
    
    page_icon="🤖",
    layout="wide",
)

st.title("🤖 AgentPM")
# -----------------------------
# Sidebar
# -----------------------------

with st.sidebar:

    st.title("🤖 AgentPM")
    st.caption("AI Product Planning")
    st.markdown("---")

    if st.button(
        "➕ New Project",
        use_container_width=True,
        type="primary",
    ):
        st.session_state["state"] = None
        st.rerun()

    st.markdown("### 📂 Projects")

    search = st.text_input(
        "",
        placeholder="🔍 Search projects...",
        label_visibility="collapsed",
    )

    projects = ProjectStore.list_projects()

    if search:
        projects = [
            p
            for p in projects
            if search.lower() in p.lower()
        ]

    if not projects:

        st.caption("No saved projects")

    else:

        for project in projects:

            if st.button(
                f"📄 {project}",
                key=f"project_{project}",
                use_container_width=True,
            ):

                st.session_state["state"] = ProjectStore.load(project)
                st.rerun()

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Projects",
            len(ProjectStore.list_projects()),
        )

    with col2:
        st.metric(
            "Version",
            "v1.0",
        )

project_name = st.text_input(
    "Project Name"
)

idea = st.text_area(
    "Project Idea",
    height=180,
)

generate = st.button(
    "Generate Plan",
    type="primary",
)

state = st.session_state["state"]


if generate:

    if not project_name:

        st.warning("Enter project name.")

    elif not idea:

        st.warning("Enter project idea.")

    else:

        with st.spinner("Generating..."):

            state = WorkflowService.generate(
                project_name,
                idea,
            )

            st.session_state["state"] = state

            ProjectStore.save(
                state,
                project_name,
            )

if state:

    st.success("✅ Planning Completed!")

    # col1, col2, col3, col4 = st.columns(4)

    # with col1:
    #     st.metric(
    #         "📚 Stories",
    #         len(state.outputs.user_stories),
    #     )

    # with col2:
    #     st.metric(
    #         "🏷️ Epics",
    #         len(state.outputs.epics),
    #     )

    # with col3:
    #     st.metric(
    #         "🚀 Sprints",
    #         len(state.outputs.sprint_plan),
    #     )

    # with col4:
    #     st.metric(
    #         "⭐ Score",
    #         f"{state.outputs.review.overall_score:.1f}/10",
    #     )

    # st.divider()

    st.divider()

    st.subheader("📦 Export Project")

    safe_name = (
        project_name
        if project_name
        else state.context.project_name
    ).replace(" ", "_")

    row1 = st.columns(3)

    with row1[0]:

        st.download_button(
            "📄 PRD",
            MarkdownExporter.export_prd(state),
            f"{safe_name}_PRD.md",
            "text/markdown",
            use_container_width=True,
        )

    with row1[1]:

        st.download_button(
            "🏗 Architecture",
            MarkdownExporter.export_architecture(state),
            f"{safe_name}_Architecture.md",
            "text/markdown",
            use_container_width=True,
        )

    with row1[2]:

        st.download_button(
            "🌐 API",
            MarkdownExporter.export_api(state),
            f"{safe_name}_API.md",
            "text/markdown",
            use_container_width=True,
        )

    row2 = st.columns(3)

    with row2[0]:

        st.download_button(
            "🗄 Database",
            MarkdownExporter.export_database_sql(state),
            f"{safe_name}_Database.sql",
            "text/plain",
            use_container_width=True,
        )

    with row2[1]:

        st.download_button(
            "📚 Stories",
            MarkdownExporter.export_stories(state),
            f"{safe_name}_Stories.md",
            "text/markdown",
            use_container_width=True,
        )

    with row2[2]:

        st.download_button(
            "🚀 Sprint",
            MarkdownExporter.export_sprints(state),
            f"{safe_name}_SprintPlan.md",
            "text/markdown",
            use_container_width=True,
        )

    st.divider()

    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs(
            [
                "📄 PRD",
                "🏗 Architecture",
                "🗄 Database",
                "🌐 API",
                "📚 Scrum",
                "📝 Review",
                "🚀 Sprint",
            ]
        )

        # ---------------------------------------------------
        # PRD
        # ---------------------------------------------------

    with tab1:

            prd = state.outputs.prd

            st.subheader("Overview")
            st.info(prd.overview)

            st.subheader("Problem Statement")
            st.warning(prd.problem_statement)

            c1, c2 = st.columns(2)

            with c1:

                st.subheader("Goals")

                for goal in prd.goals:
                    st.markdown(f"- {goal}")

            with c2:

                st.subheader("User Personas")

                for persona in prd.user_personas:
                    st.markdown(f"- {persona}")

            st.subheader("Core Features")

            for feature in prd.core_features:
                st.success(feature)

        # ---------------------------------------------------
        # Architecture
        # ---------------------------------------------------

    # with tab2:
    with tab2:

        arch = state.outputs.architecture

        st.subheader("🏗 Architecture Overview")

        st.write(arch.architecture_overview)

        st.divider()

        # ----------------------------------------
        # Technology Stack
        # ----------------------------------------

        st.subheader("⚙️ Technology Stack")

        col1, col2, col3 = st.columns(3)

        with col1:

            with st.container(border=True):

                st.markdown("### 🖥️ Frontend")

                st.markdown(f"**{arch.frontend.technology}**")

                st.write(arch.frontend.description)

        with col2:

            with st.container(border=True):

                st.markdown("### ⚙️ Backend")

                st.markdown(f"**{arch.backend.technology}**")

                st.write(arch.backend.description)

        with col3:

            with st.container(border=True):

                st.markdown("### 🗄 Database")

                st.markdown(f"**{arch.database.technology}**")

                st.write(arch.database.description)

        st.divider()

        # ----------------------------------------
        # AI Components
        # ----------------------------------------

        st.subheader("🤖 AI Components")

        if arch.ai_components:

            for component in arch.ai_components:

                st.markdown(f"- {component}")

        else:

            st.caption("No AI components.")

        st.divider()

        # ----------------------------------------
        # External Services
        # ----------------------------------------

        st.subheader("🔗 External Services")

        for service in arch.external_services:

            with st.container(border=True):

                st.markdown(f"### {service.service_name}")

                st.write(service.description)

        # ---------------------------------------------------
        # Database
        # ---------------------------------------------------

    # with tab3:
    import pandas as pd

    with tab3:

        db = state.outputs.database_schema

        st.subheader("🗄 Database Schema")

        st.subheader(db.overview)

        for table in db.tables:

            with st.expander(
                f"📋 {table.name}",
                expanded=True,
            ):

                col1, col2 = st.columns([2, 1])

                with col1:
                    st.markdown(f"**Table:** `{table.name}`")

                with col2:
                    st.markdown(f"**Primary Key:** `{table.primary_key}`")

                rows = []

                for col in table.columns:

                    rows.append(
                        {
                            "Column": col.name,
                            "Type": col.type,
                            "Nullable": "Yes" if col.nullable else "No",
                        }
                    )

                st.dataframe(
                    pd.DataFrame(rows),
                    use_container_width=True,
                    hide_index=True,
                )

                if table.foreign_keys:

                    st.markdown("**🔗 Foreign Keys**")

                    for fk in table.foreign_keys:

                        st.markdown(
                            f"- `{fk.column}` → `{fk.table}`"
                        )

        # ---------------------------------------------------
        # API
        # ---------------------------------------------------

    # with tab4:
    with tab4:

        api = state.outputs.api_design

        st.subheader("🌐 REST API Endpoints")

        method_icons = {
            "GET": "🟢",
            "POST": "🔵",
            "PUT": "🟠",
            "DELETE": "🔴",
            "PATCH": "🟣",
        }

        for endpoint in api.endpoints:

            method = endpoint.method.upper()

            icon = method_icons.get(method, "⚪")

            st.markdown(
                f"### {icon} `{method}`   `{endpoint.path}`"
            )

            st.write(endpoint.description)

            st.divider()

        # ---------------------------------------------------
        # Scrum
        # ---------------------------------------------------

    # with tab5:
    with tab5:

        st.subheader("📚 Product Backlog")

        # -------------------------
        # Epics
        # -------------------------

        st.markdown("### 🏷️ Epics")

        for epic in state.outputs.epics:

            with st.container(border=True):

                st.markdown(f"#### {epic.name}")

                st.caption(epic.description)

        st.divider()

        # -------------------------
        # User Stories
        # -------------------------

        st.markdown("### 📄 User Stories")

        for story in state.outputs.user_stories:

            with st.expander(
                f"{story.id} • {story.title}",
                expanded=True,
            ):

                st.write(story.description)

                c1, c2 = st.columns([1, 1])

                with c1:

                    st.markdown(f"**Priority**  \n{story.priority}")

                    st.markdown(f"**Story Points**  \n{story.story_points}")

                with c2:

                    st.markdown(f"**Epic**  \n{story.epic}")

                st.markdown("#### ╰┈➤ Acceptance Criteria")

                for item in story.acceptance_criteria:

                    st.markdown(f"• {item}")

        # ---------------------------------------------------
        # Review
        # ---------------------------------------------------

    with tab6:

            review = state.outputs.review

            st.metric(
                "Overall Score",
                review.overall_score,
            )

            st.subheader("Strengths")

            for item in review.strengths:
                st.success(item)

            st.subheader("Weaknesses")

            for item in review.weaknesses:
                st.error(item)

            st.subheader("Recommendations")

            for item in review.recommendations:
                st.info(item)

        # ---------------------------------------------------
        # Sprint
        # ---------------------------------------------------

    # with tab7:
    with tab7:

        if state.outputs.sprint_plan:

            # Story lookup
            story_lookup = {
                story.id: story
                for story in state.outputs.user_stories
            }

            for sprint in state.outputs.sprint_plan:

                with st.expander(
                    f"🚀 Sprint {sprint.sprint_number}",
                    expanded=True,
                ):

                    st.subheader("🎯 Goal")
                    st.write(sprint.goal)

                    stories = []

                    for story_id in sprint.user_story_ids:

                        story = story_lookup.get(story_id)

                        if story:

                            stories.append(
                                f"{story.id} • {story.title} ({story.story_points} SP)"
                            )

                        else:

                            stories.append(story_id)

                    st.subheader("📚 Stories")

                    import pandas as pd

                    rows = []

                    for story_id in sprint.user_story_ids:

                        story = story_lookup.get(story_id)

                        if story:

                            rows.append({
                                "ID": story.id,
                                "Title": story.title,
                                "Priority": story.priority,
                                "SP": story.story_points,
                            })

                    st.dataframe(
                        pd.DataFrame(rows),
                        use_container_width=True,
                        hide_index=True,
                    )

        else:

            st.warning("Sprint plan not generated.")