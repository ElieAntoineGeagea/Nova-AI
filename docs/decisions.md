# Nova AI Decision Log

This file records important architectural and technical decisions made during the development of Nova AI.

The purpose is to avoid changing direction without remembering why previous decisions were made.

---

## Decision 001 — Use One Central Orchestrator

### Decision

Nova AI will use one central orchestrator that routes tasks to specialist agents.

### Why

Using many completely independent agents would create:

- duplicated logic
- inconsistent memory
- conflicting answers
- harder maintenance
- more complicated integrations

The orchestrator will determine:

- user intent
- relevant course
- required context
- appropriate specialist agent

Specialist agents will share the same university knowledge base.

### Status

Accepted.

---

## Decision 002 — Separate Data Ingestion From AI Reasoning

### Decision

University data collection will be separated from AI agent reasoning.

### Why

Nova should not directly log into Moodle, Teams, or email every time the user asks a question.

Instead:

University Sources

↓

Ingestion / Synchronization

↓

Knowledge Base

↓

AI Agents

This makes the system:

- faster
- more reliable
- easier to test
- easier to secure
- easier to scale

### Status

Accepted.

---

## Decision 003 — Use Course-Aware RAG

### Decision

Nova will retrieve information based on the relevant university course before generating course-specific answers.

### Why

Nova must avoid mixing information from unrelated courses.

Example:

A Web Programming question should prioritize Web Programming material.

A NoSQL question should prioritize NoSQL material.

Metadata such as course, semester, source, lecture, professor, and document type will be stored where possible.

### Status

Accepted.

---

## Decision 004 — Use PostgreSQL + pgvector Initially

### Decision

Nova will initially use PostgreSQL for structured data and pgvector for semantic retrieval.

### Why

Nova requires both:

Structured information:

- assignments
- deadlines
- courses
- exams
- grades
- projects
- quiz scores

Semantic information:

- lectures
- notes
- PDFs
- professor explanations
- messages

Using PostgreSQL + pgvector keeps the initial infrastructure simpler than maintaining separate database systems.

### Status

Accepted for initial architecture.

---

## Decision 005 — Use LangGraph for Agent Orchestration

### Decision

LangGraph is the planned orchestration framework for Nova's multi-agent workflows.

### Why

Nova will require:

- routing
- multi-step workflows
- state
- specialist agents
- verification
- human approval
- long-running project workflows

The exact implementation will be evaluated during development.

### Status

Planned.

---

## Decision 006 — Prefer Official APIs Over Scraping

### Decision

Nova should use official APIs whenever available.

Examples:

- Microsoft Graph
- Moodle Web Services
- Gmail / Outlook APIs

### Why

Official APIs are generally:

- more reliable
- more secure
- easier to maintain
- less likely to break
- better suited for permissions

Browser automation or scraping should only be considered when no supported alternative exists and when it is allowed.

### Status

Accepted.

---

## Decision 007 — External Actions Require Approval Initially

### Decision

Nova may read approved sources and prepare actions, but important external actions require user confirmation.

Examples:

- sending email
- posting Teams messages
- uploading files
- submitting assignments

### Why

This reduces the risk of Nova performing an incorrect or unintended action.

### Status

Accepted.

---

## Decision 008 — Build Nova Incrementally

### Decision

Nova will be developed in versions instead of attempting the complete system immediately.

### Planned Progression

V1:
- manual document upload
- course-aware RAG
- orchestrator
- Homework Agent
- Revision Agent
- QCM Agent

V2:
- Coding Agent
- Project Agent
- Mock Exam Agent
- Verification Agent
- academic memory

V3:
- Teams integration
- email integration

V4:
- Moodle synchronization
- deadline automation
- calendar integration

V5:
- adaptive study planning
- event-driven automation
- dashboard
- advanced workflows

### Status

Accepted.