<div align="center">

# AgentPM

**Turn a one-line idea into a complete, engineering-ready product plan.**

A multi-agent system that simulates a product team — Product Manager, Software Architect, Scrum Master, Engineering Reviewer, Sprint Planner — orchestrated through a stateful [LangGraph](https://github.com/langchain-ai/langgraph) workflow. Output is a PRD, technical architecture, database schema, REST API design, backlog, and sprint plan.

[![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/LangGraph-stateful_agents-1C3C3C?style=flat-square&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![Pydantic](https://img.shields.io/badge/Pydantic-v2-E92063?style=flat-square&logo=pydantic&logoColor=white)](https://docs.pydantic.dev/)
[![Streamlit](https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![OpenRouter](https://img.shields.io/badge/OpenRouter-LLM_gateway-6E56CF?style=flat-square)](https://openrouter.ai/)

[Overview](#overview) · [Architecture](#architecture) · [Agents](#the-agents) · [Quickstart](#quickstart) · [Usage](#usage) · [Engineering notes](#engineering-notes) · [Status](#status--known-gaps)

</div>


  SCREENSHOTS

<div align="center">
  <img src="docs/generate.png"  alt="Generating a plan from a one-line idea" width="800">
  <br><br>
  <img src="docs/prd.png"       alt="Generated PRD" width="800">
  <br><br>
  <img src="docs/database.png"  alt="Generated database schema" width="800">
</div>


---

## Overview

Planning is the least-automated part of the software lifecycle. Writing a PRD, choosing an architecture, modelling a database, designing an API, slicing epics into stories and packing them into sprints takes a cross-functional team days — all before any product code exists.

AgentPM takes an idea:

> *"Build a basic todo app for college students"*

and returns an internally consistent planning package:

| Artifact | Produced by | Contents |
| :--- | :--- | :--- |
| **PRD** | `PMAgent` | Overview, problem statement, goals, personas, core features, functional & non-functional requirements |
| **Architecture** | `ArchitectAgent` | Architecture overview, frontend / backend / database stack, AI components, external services |
| **Database schema** | `ArchitectAgent` | Tables, typed columns, nullability, primary keys, foreign keys — exportable as runnable `CREATE TABLE` SQL |
| **API design** | `ArchitectAgent` | 6–8 REST endpoints with method, path and description |
| **Product backlog** | `ScrumAgent` | Epics plus user stories with acceptance criteria, priority and story points |
| **Engineering review** | `ReviewerAgent` | Score out of 10, strengths, weaknesses, recommendations |
| **Sprint plan** | `SprintPlannerAgent` | 2–3 sprints with goals and story allocation |

Every artifact is a validated Pydantic model, not unstructured LLM prose — so it can be rendered, exported, diffed and fed into downstream tooling.

### Design decisions

| Decision | Rationale |
| :--- | :--- |
| **Specialised agents over one mega-prompt** | Each agent owns one responsibility with a tightly scoped prompt. Output quality stays high and failures stay isolated to a single stage. |
| **Structured output, always** | Agents are constrained to emit strict JSON, parsed and coerced into Pydantic models. Malformed shapes are normalised rather than crashed on. |
| **State is the contract** | One `ProjectState` object flows through the graph. Agents read what they need and write only their own slice. |
| **Context compounds** | The Architect sees the PRD; the Scrum Master sees the features; the Reviewer sees everything. Later stages are grounded in earlier ones, which is what keeps the plan coherent instead of a bag of unrelated documents. |
| **Provider-agnostic LLM layer** | `LLMService` hides the backend. Swapping hosted OpenRouter for local Ollama is a one-line change. |
| **Checkpointed graph** | LangGraph's `MemorySaver` keeps each run addressable by `thread_id`. |

---

## Architecture

### Layered view

```mermaid
flowchart TB
    subgraph L1["Presentation"]
        UI["Streamlit app<br/><code>app/ui/streamlit_app.py</code>"]
        CLI["Smoke-test entrypoint<br/><code>main.py</code>"]
    end

    subgraph L2["Services"]
        WS["WorkflowService<br/><i>invoke graph, validate result</i>"]
        EX["MarkdownExporter<br/><i>Markdown / SQL artifacts</i>"]
        PS["ProjectStore<br/><i>JSON persistence</i>"]
    end

    subgraph L3["Orchestration — LangGraph"]
        GRAPH["StateGraph&lt;ProjectState&gt;"]
        CP["MemorySaver<br/><i>checkpointer</i>"]
    end

    subgraph L4["Agents"]
        BA["BaseAgent<br/><i>abstract</i>"]
        PM["PMAgent"]
        AR["ArchitectAgent"]
        SC["ScrumAgent"]
        RV["ReviewerAgent"]
        SP["SprintPlannerAgent"]
        DA["DiscoveryAgent"]
    end

    subgraph L5["Infrastructure"]
        LLM["LLMService<br/><i>provider abstraction + JSON repair</i>"]
        OR["OpenRouterService"]
        OL["OllamaService"]
    end

    subgraph L6["Domain"]
        MODELS["Pydantic models<br/><code>ProjectState · PRD · Architecture<br/>DatabaseSchema · ApiDesign · Epic<br/>UserStory · Sprint · ReviewReport</code>"]
    end

    UI --> WS
    CLI --> GRAPH
    UI --> EX
    UI --> PS
    WS --> GRAPH
    GRAPH <--> CP
    GRAPH --> PM & AR & SC & RV & SP
    BA -.inherited by.-> PM & AR & SC & RV & SP & DA
    PM & AR & SC & RV & SP --> LLM
    LLM --> OR
    LLM -.swappable.-> OL
    PM & AR & SC & RV & SP -.read / write.-> MODELS
```

### Agent pipeline

The workflow is a `StateGraph` compiled with a checkpointer. Each node mutates the shared `ProjectState` and stamps `workflow.current_stage`.

```mermaid
flowchart LR
    START(["Idea"]) --> PM

    PM["<b>PM Agent</b><br/>PRD"]
    AR["<b>Architect Agent</b><br/>Architecture · DB · API"]
    SC["<b>Scrum Agent</b><br/>Epics · User stories"]
    RV["<b>Reviewer Agent</b><br/>Quality report"]
    HR["<b>Human review</b><br/>approval gate"]
    SP["<b>Sprint Planner</b><br/>Sprint plan"]

    PM --> AR --> SC --> RV --> HR --> SP --> DONE(["Plan"])

    style START fill:#6366f1,color:#fff,stroke:none
    style DONE fill:#22c55e,color:#fff,stroke:none
    style PM fill:#1e293b,color:#fff,stroke:#475569
    style AR fill:#1e293b,color:#fff,stroke:#475569
    style SC fill:#1e293b,color:#fff,stroke:#475569
    style RV fill:#1e293b,color:#fff,stroke:#475569
    style HR fill:#7c3aed,color:#fff,stroke:#a78bfa
    style SP fill:#1e293b,color:#fff,stroke:#475569
```

### Request lifecycle

```mermaid
sequenceDiagram
    autonumber
    participant U as User
    participant S as Streamlit UI
    participant W as WorkflowService
    participant G as LangGraph
    participant A as Agents
    participant L as LLMService
    participant M as OpenRouter
    participant D as ProjectStore

    U->>S: Project name + idea
    S->>W: generate(name, idea)
    W->>G: invoke(ProjectState, thread_id=name)

    loop for each agent node
        G->>A: run(state)
        A->>L: generate(prompt)
        L->>M: chat.completions (temp 0.2)
        M-->>L: raw JSON string
        L-->>A: parsed dict (fences stripped)
        A->>A: normalise into Pydantic model
        A-->>G: mutated state
    end

    G-->>W: final state dict
    W-->>S: ProjectState (validated)
    S->>D: save(state, project_name)
    S-->>U: 7 tabs + 6 downloadable artifacts
```

### The state object

Everything the system knows lives in one Pydantic tree — the contract between every agent.

```python
ProjectState
├── idea:           str
├── clarifications: list[ClarificationItem]   # question, answer
├── context:        ProjectContext            # project_name, description, target_users, problem_statement
├── outputs:        GeneratedOutputs
│   ├── prd:              PRD | None
│   ├── architecture:     Architecture | None
│   ├── database_schema:  DatabaseSchema | None
│   ├── api_design:       ApiDesign | None
│   ├── epics:            list[Epic] | None
│   ├── user_stories:     list[UserStory] | None
│   ├── sprint_plan:      list[Sprint] | None
│   ├── review:           ReviewReport | None
│   └── human_review:     HumanReview | None
└── workflow:       WorkflowMetadata          # current_stage, confidence_score, approval_status, waiting_for_approval
```

---

## The Agents

Each agent extends `BaseAgent`, which injects the shared `LLMService`. Adding a specialist means subclassing it, writing a prompt, and wiring one node into the graph.

| Agent | Role | Reads | Writes |
| :--- | :--- | :--- | :--- |
| **DiscoveryAgent**<br/><sub>`discovery_agent.py`</sub> | Detects gaps in the idea (platform, target users, scope), scores confidence, generates one clarification question per gap. *Not yet wired into the graph — see [Status](#status--known-gaps).* | `idea` | `clarifications`<br/>`workflow.confidence_score` |
| **PMAgent**<br/><sub>`pm_agent.py`</sub> | Builds the PRD across three focused LLM calls — basics, product definition, requirements — rather than one overloaded prompt. Normalises requirements arriving as strings *or* objects. | `idea`<br/>`clarifications` | `outputs.prd` |
| **ArchitectAgent**<br/><sub>`architect_agent.py`</sub> | Three sequential passes: system architecture, then a 3-table schema grounded in that architecture, then a REST API grounded in both. Defensive coercion on every nested field. | `outputs.prd` | `outputs.architecture`<br/>`outputs.database_schema`<br/>`outputs.api_design` |
| **ScrumAgent**<br/><sub>`scrum_agent.py`</sub> | Derives exactly 4 epics from core features, then generates one user story per epic with acceptance criteria, priority and story points in a single call. | `outputs.prd` | `outputs.epics`<br/>`outputs.user_stories` |
| **ReviewerAgent**<br/><sub>`reviewer_agent.py`</sub> | Acts as an Engineering Manager. Audits the plan for consistency and completeness — explicitly forbidden from inventing new scope. | PRD · architecture · epics · stories | `outputs.review` |
| **SprintPlannerAgent**<br/><sub>`sprint_planner_agent.py`</sub> | Packs stories into 2–3 sprints with a goal each, enforcing that every story is scheduled exactly once. | `outputs.user_stories` | `outputs.sprint_plan` |

---

## Tech Stack

| Layer | Technology | Why |
| :--- | :--- | :--- |
| Orchestration | LangGraph | Stateful, cyclic, checkpointable agent graphs — the right primitive for multi-step planning |
| Validation | Pydantic v2 | Runtime schema enforcement on every LLM output |
| LLM gateway | OpenRouter (OpenAI-compatible SDK) | One API key, hundreds of models, easy A/B testing |
| Local inference | Ollama | Free, private, offline-capable alternative |
| UI | Streamlit | Python-native data app with rich built-in widgets |
| Data display | pandas | Tabular rendering of schemas and sprint backlogs |
| Persistence | JSON + LangGraph `MemorySaver` | Zero-infrastructure, git-diffable project files |
| Config | python-dotenv | Twelve-factor environment configuration |

---

## Quickstart

### Prerequisites

- Python 3.12+
- An [OpenRouter API key](https://openrouter.ai/keys), or a local [Ollama](https://ollama.com/) install

### 1 · Clone

```bash
git clone https://github.com/sainathkhot/agentpm.git
```

```bash
cd agentpm
```

### 2 · Create a virtual environment

```bash
python -m venv .venv
```

<details open>
<summary><b>Windows (PowerShell)</b></summary>

```bash
.venv\Scripts\Activate.ps1
```
</details>

<details>
<summary><b>macOS / Linux</b></summary>

```bash
source .venv/bin/activate
```
</details>

### 3 · Install dependencies

```bash
pip install -r requirements.txt openai pandas
```

> `openai` (the OpenRouter client) and `pandas` (used by the Streamlit tables) are required at runtime but not yet listed in `requirements.txt`. Installing them explicitly avoids an `ImportError` on first run.

### 4 · Configure environment

Create a `.env` file in the project root:

```dotenv
# OpenRouter (default provider)
OPENROUTER_API_KEY=sk-or-v1-xxxxxxxxxxxxxxxxxxxxxxxx
OPENROUTER_MODEL=mistralai/mistral-small-3.2-24b-instruct

# Ollama (optional local provider)
# OLLAMA_BASE_URL=http://localhost:11434
# OLLAMA_MODEL=llama3.1
```

| Variable | Required | Description |
| :--- | :---: | :--- |
| `OPENROUTER_API_KEY` | yes | Your OpenRouter API key |
| `OPENROUTER_MODEL` | yes | Model slug, e.g. `mistralai/mistral-small-3.2-24b-instruct` |
| `OLLAMA_BASE_URL` | — | Ollama server URL, only when using the local provider |
| `OLLAMA_MODEL` | — | Local model tag, e.g. `llama3.1` |

`.env` is git-ignored. Never commit API keys.

### 5 · Launch

```bash
streamlit run app/ui/streamlit_app.py
```

Open **http://localhost:8501**, enter a project name and an idea, then hit **Generate Plan**.

---

## Usage

### Web app

1. **Name the project** — this becomes the LangGraph `thread_id` *and* the saved filename.
2. **Describe the idea** in a sentence or two.
3. **Generate Plan** — the graph runs every agent end to end.
4. **Explore** the seven tabs: PRD · Architecture · Database · API · Scrum · Review · Sprint.
5. **Export** any artifact with one click.
6. **Reload** past projects from the searchable sidebar.

### Programmatic

The graph is callable directly, without the UI:

```python
from app.services.workflow_service import WorkflowService
from app.exporters.markdown_exporter import MarkdownExporter
from app.storage.project_store import ProjectStore

state = WorkflowService.generate(
    project_name="TaskFlow",
    idea="A collaborative task manager for remote engineering teams",
)

print(state.outputs.prd.overview)
print(f"Review score: {state.outputs.review.overall_score}/10")

# Executable DDL straight out of the plan
print(MarkdownExporter.export_database_sql(state))

ProjectStore.save(state, "TaskFlow")
```

### Smoke test

`main.py` runs the same graph headlessly against a hardcoded idea and prints every artifact to stdout. Useful for checking the pipeline end to end without the UI:

```bash
python main.py
```

### Switching to a local model

For zero-cost, fully offline runs, edit [`app/services/llm_service.py`](app/services/llm_service.py):

```python
from app.services.ollama_service import OllamaService

class LLMService:
    def __init__(self):
        self.provider = OllamaService()   # was OpenRouterService()
```

---

## Project Structure

```
agentpm/
├── app/
│   ├── agents/                     # Agent layer — one specialist per file
│   │   ├── base_agent.py           #   Abstract base: shared LLM access
│   │   ├── discovery_agent.py      #   Gap analysis + clarification questions
│   │   ├── pm_agent.py             #   PRD generation (3-call strategy)
│   │   ├── architect_agent.py      #   Architecture + DB schema + REST API
│   │   ├── scrum_agent.py          #   Epics + user stories
│   │   ├── reviewer_agent.py       #   Quality audit & scoring
│   │   └── sprint_planner_agent.py #   Sprint allocation
│   │
│   ├── graph/                      # Orchestration layer
│   │   ├── state.py                #   ProjectState — the shared contract
│   │   ├── workflow.py             #   StateGraph wiring & compilation
│   │   ├── human_node.py           #   Human-in-the-loop node
│   │   ├── approval.py             #   Approval gate + conditional router
│   │   └── router.py               #   Reserved for conditional edges
│   │
│   ├── models/
│   │   └── state_models.py         # Domain layer — all Pydantic schemas
│   │
│   ├── services/                   # Infrastructure layer
│   │   ├── llm_service.py          #   Provider abstraction + JSON repair
│   │   ├── openrouter_service.py   #   Hosted inference
│   │   ├── ollama_service.py       #   Local inference
│   │   └── workflow_service.py     #   Graph invocation facade
│   │
│   ├── persistence/checkpointer.py # LangGraph MemorySaver
│   ├── storage/project_store.py    # JSON save / load / list
│   ├── exporters/                  # Markdown + SQL DDL generation
│   ├── human/human_review.py       # Terminal approval prompt
│   └── ui/streamlit_app.py         # Presentation layer
│
├── projects/                       # Saved plans (one JSON per project)
├── main.py                         # Headless smoke test
├── requirements.txt
└── .env                            # git-ignored
```

---

## Engineering notes

**Multi-call prompt decomposition.** `PMAgent` deliberately splits PRD generation into *basics*, *definition* and *requirements*. Small, single-purpose prompts produce markedly more reliable JSON than one prompt asking for a seven-field document.

**Context chaining.** Each stage is grounded in the last: the schema prompt receives the architecture overview, the API prompt receives the chosen backend and database technologies, and the reviewer receives the entire plan. This is what keeps output internally consistent rather than a set of unrelated documents.

**Tolerant deserialisation.** LLMs are inconsistent about key names and types. Every builder — `build_requirement`, `build_epic`, `build_user_story`, `build_sprint` — accepts alternate shapes (a bare string where an object was expected, `name` instead of `title`, `"5"` instead of `5`) and coerces them into the canonical model rather than raising.

**Prompt-level constraints as guardrails.** Cardinality is enforced in the prompt — *exactly 4 epics*, *exactly 3 acceptance criteria*, *primary key must be a STRING, no composite keys* — which keeps downstream rendering and SQL generation predictable.

**Deterministic settings.** `temperature=0.2` across both providers. Planning artifacts should be reproducible, not creative.

---

## Status & known gaps

Honest state of the project, and what comes next.

| Area | Status |
| :--- | :--- |
| PM → Architect → Scrum → Reviewer → Sprint pipeline | Working end to end |
| Streamlit UI, 7 artifact tabs, 6 exports | Working |
| Project save / load / search | Working |
| `DiscoveryAgent` | Implemented but not wired into the graph — no interactive clarification loop yet |
| Human review node | Present as a pass-through; `approval_router` in `approval.py` is written but not connected, so rejection cannot yet cycle back to `PMAgent` |
| JSON parse failures | Raise rather than re-prompt — no automatic retry |
| FastAPI service layer | `fastapi` and `uvicorn` are in `requirements.txt` but no HTTP layer exists yet |
| Tests | `tests/` is empty |

Planned next:

- Wire `DiscoveryAgent` in as an interactive clarification loop before the PM stage
- Connect `approval_router` so rejection cycles back with feedback
- Automatic re-prompt on JSON parse failure
- REST API over the workflow
- Per-node streaming progress in the UI instead of a single spinner
- Jira / Linear / GitHub Projects export
- Mermaid ERD and C4 diagram generation from the schema and architecture models
- Golden-file tests for the parsers, mocked-LLM tests for the agents

---

## Extending

Adding a new agent is intentionally cheap:

1. Subclass `BaseAgent` in `app/agents/`.
2. Define its output schema in `app/models/state_models.py` and add the field to `GeneratedOutputs`.
3. Implement `run(state) -> ProjectState`.
4. Register a node and an edge in `app/graph/workflow.py`.
5. Render it in the Streamlit UI and, if exportable, in `MarkdownExporter`.

---

<div align="center">

Built by [Sainath Khot](https://github.com/sainathkhot)

</div>
