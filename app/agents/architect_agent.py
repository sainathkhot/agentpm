from app.agents.base_agent import BaseAgent
from app.graph.state import ProjectState
from app.models.state_models import (
    Architecture,
    TechnologyComponent,
    ExternalService,
    DatabaseSchema,
    DatabaseTable,
    DatabaseColumn,
    ForeignKey,
    ApiDesign,
    ApiEndpoint,
)


class ArchitectAgent(BaseAgent):
    """
    Generates all technical artifacts.

    Responsibilities

    1. Architecture
    2. Database Schema
    3. API Design
    """

    def __init__(self):
        super().__init__()

    # -------------------------------------------------
    # ARCHITECTURE
    # -------------------------------------------------

    def generate_architecture(
        self,
        state: ProjectState,
    ):

        prd = state.outputs.prd

        architecture_context = f"""
Project Overview:
{prd.overview}

Core Features:
{chr(10).join(f"- {feature}" for feature in prd.core_features)}

Functional Requirements:
{chr(10).join(f"- {req.description}" for req in prd.functional_requirements)}
"""

        prompt = f"""
You are a Senior Software Architect.

Generate ONLY the software architecture.

Return ONLY valid JSON.

{{
    "architecture_overview":"",

    "frontend":{{
        "technology":"",
        "description":""
    }},

    "backend":{{
        "technology":"",
        "description":""
    }},

    "database":{{
        "technology":"",
        "description":""
    }},

    "ai_components":[],

    "external_services":[
        {{
            "service_name":"",
            "description":""
        }}
    ]
}}

Project

{architecture_context}

Rules

- Return ONLY JSON.
- frontend, backend and database contain ONLY technology and description.
- ai_components must be strings.
- external_services must contain service_name and description.
"""

        response = self.generate(prompt)

        print("\n===== ARCHITECTURE =====\n")
        print(response)

        data = self.llm.parse_json_response(response)

        ai_components = []

        for component in data.get("ai_components", []):

            if isinstance(component, str):

                ai_components.append(component)

            elif isinstance(component, dict):

                ai_components.append(

                    component.get(
                        "component_name",
                        component.get(
                            "name",
                            "AI Component",
                        ),
                    )

                )

        services = []

        for service in data.get(
            "external_services",
            [],
        ):

            services.append(

                ExternalService(

                    service_name=service.get(
                        "service_name",
                        service.get(
                            "name",
                            "Unknown Service",
                        ),
                    ),

                    description=service.get(
                        "description",
                        "",
                    ),

                )

            )

        return Architecture(

            architecture_overview=data.get(
                "architecture_overview",
                "",
            ),

            frontend=TechnologyComponent(
                **data["frontend"]
            ),

            backend=TechnologyComponent(
                **data["backend"]
            ),

            database=TechnologyComponent(
                **data["database"]
            ),

            ai_components=ai_components,

            external_services=services,

        )
    

    # -------------------------------------------------
    # DATABASE SCHEMA
    # -------------------------------------------------

    def generate_database_schema(
        self,
        state: ProjectState,
    ):

        prd = state.outputs.prd
        architecture = state.outputs.architecture

        prompt = f"""
You are a Senior Database Architect.

Project Overview:
{prd.overview}

Core Features:
{chr(10).join(f"- {feature}" for feature in prd.core_features)}

Architecture:
{architecture.architecture_overview}

Return ONLY valid JSON.

{{
    "overview":"",

    "tables":[
        {{
            "name":"",

            "columns":[
                {{
                    "name":"",
                    "type":"",
                    "nullable":false
                }}
            ],

            "primary_key":"",

            "foreign_keys":[
                {{
                    "table":"",
                    "column":""
                }}
            ]
        }}
    ]
}}

Rules

- Generate EXACTLY 3 practical tables.
- Use SQL data types.
- primary_key must be a STRING.
- Do NOT generate composite keys.
- foreign_keys must contain table and column.
- Return ONLY JSON.
"""

        response = self.generate(prompt)

        print("\n===== DATABASE =====\n")
        print(response)

        data = self.llm.parse_json_response(response)

        tables = []

        for table in data.get(
            "tables",
            [],
        ):

            columns = []

            for column in table.get(
                "columns",
                [],
            ):

                columns.append(

                    DatabaseColumn(

                        name=column.get(
                            "name",
                            "",
                        ),

                        type=column.get(
                            "type",
                            "VARCHAR(255)",
                        ),

                        nullable=column.get(
                            "nullable",
                            False,
                        ),

                    )

                )

            foreign_keys = []

            for fk in table.get(
                "foreign_keys",
                [],
            ):

                foreign_keys.append(

                    ForeignKey(

                        table=fk.get(
                            "table",
                            "",
                        ),

                        column=fk.get(
                            "column",
                            "",
                        ),

                    )

                )

            tables.append(

                DatabaseTable(

                    name=table.get(
                        "name",
                        "",
                    ),

                    columns=columns,

                    primary_key=table.get(
                        "primary_key",
                        "",
                    ),

                    foreign_keys=foreign_keys,

                )

            )

        return DatabaseSchema(

            overview=data.get(
                "overview",
                "",
            ),

            tables=tables,

        )
    
    # -------------------------------------------------
    # API DESIGN
    # -------------------------------------------------

    def generate_api_design(
        self,
        state: ProjectState,
    ):

        prd = state.outputs.prd
        architecture = state.outputs.architecture

        prompt = f"""
You are a Senior Backend Architect.

Project Overview:
{prd.overview}

Core Features:
{chr(10).join(f"- {feature}" for feature in prd.core_features)}

Backend:
{architecture.backend.technology}

Database:
{architecture.database.technology}

Return ONLY valid JSON.

{{
    "endpoints":[
        {{
            "method":"",
            "path":"",
            "description":""
        }}
    ]
}}

Rules

- Generate between 6 and 8 REST endpoints.
- Use GET, POST, PUT and DELETE.
- Use REST naming conventions.
- Return ONLY JSON.
"""

        response = self.generate(prompt)

        print("\n===== API DESIGN =====\n")
        print(response)

        data = self.llm.parse_json_response(response)

        endpoints = []

        for endpoint in data.get(
            "endpoints",
            [],
        ):

            endpoints.append(

                ApiEndpoint(

                    method=endpoint.get(
                        "method",
                        "GET",
                    ),

                    path=endpoint.get(
                        "path",
                        "/",
                    ),

                    description=endpoint.get(
                        "description",
                        "",
                    ),

                )

            )

        return ApiDesign(
            endpoints=endpoints
        )

    # -------------------------------------------------
    # RUN
    # -------------------------------------------------

    def run(
        self,
        state: ProjectState,
    ) -> ProjectState:

        # --------------------------
        # Architecture
        # --------------------------

        architecture = self.generate_architecture(
            state
        )

        state.outputs.architecture = architecture

        # --------------------------
        # Database
        # --------------------------

        database_schema = self.generate_database_schema(
            state
        )

        state.outputs.database_schema = database_schema

        # --------------------------
        # API
        # --------------------------

        api_design = self.generate_api_design(
            state
        )

        state.outputs.api_design = api_design

        return state