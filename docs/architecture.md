# Nova AI Architecture

## 1. Project Purpose

Nova AI is a personal university AI operating system designed to help with:

- Homework
- University projects
- Revision
- QCM / MCQ practice
- Mock exams
- Coding assignments
- Academic research
- Deadline tracking
- Course organization
- University communication
- Study planning

Nova AI will eventually connect directly to university services such as:

- Microsoft Teams
- University email
- Moodle
- Calendar
- Cloud file storage

---

## 2. High-Level Architecture

Nova AI will follow this general structure:

University Sources

- Moodle
- Microsoft Teams
- Email
- Calendar
- University files

↓

Data Ingestion Layer

↓

University Knowledge Base

↓

Course-Aware Retrieval / RAG

↓

Nova Orchestrator

↓

Specialized Agents

↓

Verification Agent

↓

Final Response or Approved Action

---

## 3. Nova Orchestrator

Nova will have one central orchestrator.

Its responsibilities are:

- Understand the user's request
- Identify the relevant course
- Determine the required task
- Retrieve relevant university information
- Select the correct specialist agent
- Coordinate multiple agents when required
- Send important outputs through verification

Specialist agents should not operate as completely isolated systems.

They should share the same university knowledge base.

---

## 4. Planned Agents

Initial planned agents include:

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

More agents may be added later when there is a clear need.

---

## 5. Knowledge Layer

Nova will store two main types of information.

### Structured Data

Examples:

- Courses
- Assignments
- Deadlines
- Exams
- Grades
- Projects
- Quiz results
- Study sessions
- File metadata

Planned technology:

PostgreSQL

### Semantic Knowledge

Examples:

- Lecture PDFs
- Notes
- PowerPoints
- Professor explanations
- Previous exams
- Teams messages
- Relevant emails

Planned technology:

PostgreSQL with pgvector

---

## 6. Retrieval-Augmented Generation

Nova will use course-aware RAG.

Example:

User asks a Web Programming question

↓

Nova identifies the course

↓

Nova searches only relevant Web Programming material

↓

Relevant information is retrieved

↓

Specialized agent creates the answer

↓

Verification

↓

Final response

Professor and official course material should usually have priority over general internet information for course-specific questions.

---

## 7. Integrations

Planned integrations:

### Microsoft

- Teams
- Outlook Email
- Outlook Calendar
- SharePoint
- Microsoft Graph

### Moodle

Preferred integration:

- Moodle Web Services / official Moodle API

Manual document upload may be used before automatic Moodle integration is built.

### Google

Possible integrations:

- Google Drive
- Google Calendar

---

## 8. Permission Model

Nova should use the principle of least privilege.

### Level 1 — Read

Nova can read approved university information.

### Level 2 — Create Locally

Nova can create:

- Notes
- Revision sheets
- QCMs
- Draft assignments
- Study plans

### Level 3 — Prepare Actions

Nova can prepare:

- Emails
- Teams messages
- Files
- Submission drafts

### Level 4 — External Actions

Initially require explicit user approval:

- Send emails
- Send Teams messages
- Upload university files
- Submit assignments
- Modify external university systems

---

## 9. Planned Technology Stack

### Frontend

Initially:

- Streamlit

Possible later frontend:

- Next.js

### Backend

- Python
- FastAPI

### Agent Orchestration

- LangGraph

### Database

- PostgreSQL
- pgvector

### Automation

Possible tools:

- Python background workers
- n8n for simple automation and triggers

n8n should not become Nova's primary reasoning system.

---

## 10. Development Strategy

Nova will be built incrementally.

### V1

- Chat interface
- Course system
- Manual document upload
- Course-aware RAG
- Orchestrator
- Homework Agent
- Revision Agent
- QCM Agent

### V2

- Coding Agent
- Project Agent
- Mock Exam Agent
- Verification Agent
- Academic memory
- Quiz performance tracking

### V3

- Email integration
- Teams integration

### V4

- Moodle synchronization
- Automatic deadlines
- Calendar integration
- Automatic document ingestion

### V5

- Adaptive study planning
- Weak-topic tracking
- Event-driven workflows
- Dashboard
- Advanced automation

---

## 11. Core Development Principles

Nova should:

1. Prefer official APIs over fragile scraping.
2. Keep credentials and secrets outside Git.
3. Separate data ingestion from AI reasoning.
4. Keep agents modular.
5. Use a shared university knowledge base.
6. Prioritize official course material for course-specific questions.
7. Require user approval for important external actions.
8. Record major architecture decisions.
9. Build and test incrementally.
10. Keep the system understandable and maintainable.