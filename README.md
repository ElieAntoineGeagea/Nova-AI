# Nova AI

Nova AI is a personal multi-agent AI operating system designed to help manage university work, studying, assignments, projects, revision, exams, and academic automation.

## Current Status

Nova AI is currently in the **Project Foundation / Pre-V1 Setup** phase.

No main application code has been written yet.

## Main Goals

Nova AI will eventually support:

- University course management
- Homework assistance
- Revision sheets
- QCM / MCQ generation
- Mock exams
- Project management
- Coding assistance
- Academic research
- Deadline tracking
- Study planning
- Course-aware RAG
- Academic memory
- Microsoft Teams integration
- University email integration
- Moodle integration
- Calendar integration
- Multi-agent workflows
- Automated university data ingestion

## Core Architecture

Nova AI will follow this general flow:

University Sources

↓

Data Ingestion

↓

University Knowledge Base

↓

Course-Aware RAG

↓

Nova Orchestrator

↓

Specialized Agents

↓

Verification

↓

Final Response or Approved Action

## Planned Agents

Nova may include:

- Homework Agent
- Revision Agent
- QCM Agent
- Coding Agent
- Project Agent
- Mock Exam Agent
- Research Agent
- Citation Agent
- Study Planner Agent
- Deadline Agent
- Communication Agent
- Verification Agent

## Planned Technology Stack

### Backend

- Python
- FastAPI

### Agent Orchestration

- LangGraph

### Database

- PostgreSQL
- pgvector

### Initial Interface

- Streamlit

### Integrations

Planned:

- Microsoft Teams
- Outlook / University Email
- Moodle
- Calendar
- Cloud storage

## Development Phases

### V1

Core university assistant with:

- Manual course documents
- Course-aware RAG
- Homework Agent
- Revision Agent
- QCM Agent

### V2

Advanced agents and academic memory.

### V3

Email and Microsoft Teams integration.

### V4

Moodle and university automation.

### V5

Adaptive study planning and a complete university AI operating system.

## Documentation

Detailed project documentation is available inside:

`docs/`

Including:

- `architecture.md`
- `source-policy.md`
- `setup-log.md`
- `decisions.md`
- `roadmap.md`

## Security

Secrets must never be committed to this repository.

Examples:

- API keys
- Access tokens
- Passwords
- Database credentials
- Microsoft client secrets
- Moodle tokens
- `.env` files

Use `.env.example` only to document required environment variables.

---

Nova AI is being developed incrementally with reliability, security, and maintainability prioritized over unnecessary complexity.