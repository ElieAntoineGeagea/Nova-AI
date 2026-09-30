# Nova AI Roadmap

This roadmap defines the development phases of Nova AI.

Nova is developed incrementally. Each version should be stable and genuinely useful before major new capabilities are added.

Reliability, grounding, maintainability, privacy, and performance take priority over feature count.

---

# Phase 0 — Project Foundation

## Goal

Prepare the project architecture, repository, data organization, security rules, and development workflow.

## Completed

- GitHub repository created
- local project structure created
- `.gitignore` configured
- `.env.example` prepared
- security rules defined
- architecture documented
- source priority policy created
- setup log created
- decision log created
- development roadmap created
- course configuration created
- document metadata structure created
- private academic data separated from Git
- Python virtual environment configured
- Ollama local runtime configured
- local vision model installed
- local embedding model installed

## Status

**Complete**

---

# Nova V1 — Core University Assistant

## Goal

Build a functional local university AI assistant capable of understanding indexed course material and supporting the student's main academic workflows.

## Current Status

**Core V1 complete and production validated.**

Final documentation and cleanup are in progress.

---

## V1.1 — Course Management

Nova supports multiple configured university courses.

Current configured courses include:

- Data Structures and Algorithms
- Web Programming
- Analyse de projet
- NoSQL
- Architecture des ordinateurs
- AI
- Innovation Thinking
- Ethique et entreprise
- Natural Language Processing

Course configuration is stored centrally so agents can share the same course identifiers.

### Status

**Complete**

---

## V1.2 — Document Organization

Nova uses a structured private data hierarchy for university material.

Course folders may contain:

```text
lectures/
assignments/
labs/
projects/
past-exams/
professor-material/
personal-notes/
```

Private academic files remain outside Git.

### Status

**Complete**

---

## V1.3 — Document Processing

Nova can process university PDF documents.

Two processing paths are supported.

### Text PDFs

```text
PDF
↓
Text extraction
↓
Chunking
↓
Embeddings
↓
Persistent database
```

### Image-Only PDFs

```text
PDF
↓
Page rendering
↓
Local vision model
↓
Structured text extraction
↓
Chunking
↓
Embeddings
↓
Persistent database
```

The current vision model is:

```text
qwen2.5vl:3b
```

### Status

**Complete**

---

## V1.4 — Local Embeddings

Nova generates embeddings locally using Ollama.

Current embedding model:

```text
embeddinggemma
```

Current embedding dimension:

```text
768
```

### Status

**Complete**

---

## V1.5 — Persistent Knowledge Base

Nova uses a permanent local database:

```text
data/processed/nova.db
```

The database stores indexed chunks and their embeddings.

Nova currently supports:

- persistent storage
- course filtering
- document filtering
- chunk retrieval
- duplicate-document detection
- duplicate-ingestion prevention

### Status

**Complete**

---

## V1.6 — Production Ingestion Pipeline

Nova includes a production ingestion pipeline.

Current flow:

```text
Discover document
↓
Generate stable document identity
↓
Check whether already indexed
↓
Process document
↓
Extract text or run vision
↓
Create chunks
↓
Generate embeddings
↓
Store in nova.db
```

Vision ingestion reports page-level progress.

### Status

**Complete**

---

## V1.7 — First Production Course

The first course fully indexed in Nova is:

```text
Web Programming
```

Indexed material:

- 6 lecture PDFs
- 2 assignment PDFs
- 1 syllabus PDF

Total:

```text
9 documents
115 PDF pages
111 indexed chunks
```

### Status

**Complete**

---

# V1 Core AI Architecture

## Nova Orchestrator

Nova has one central Orchestrator.

Supported intents:

```text
course_qa
homework
summary
qcm
mock_exam
```

The Orchestrator determines the correct workflow for each request.

Fast deterministic Python routing is used before falling back to an LLM.

### Status

**Complete**

---

## Course Router

Nova can identify courses using:

- explicit course names
- course short names
- local LLM fallback when necessary

Explicit course references are handled without an unnecessary LLM call.

### Status

**Complete**

---

# V1 Academic Workflows

## 1. Course Q&A

Nova can answer grounded questions using indexed course material.

Features:

- course-aware retrieval
- explicit lecture targeting
- explicit assignment targeting
- syllabus targeting
- semantic retrieval
- source-grounded answers
- source citations
- restricted document retrieval when explicitly requested

For explicit document questions, Nova ranks chunks inside the requested document instead of sending the entire document to the answer model.

### Production Validation

Validated with:

```text
What is Flexbox according to Lecture 4 in Web Programming?
```

### Status

**Complete**

---

## 2. Homework Agent

Nova can analyze assignments and help the student understand what must be completed.

Features:

- assignment detection
- explicit assignment isolation
- complete short-assignment retrieval
- technical requirement preservation
- submission requirement preservation
- evidence verification
- distinction between requirements and suggested workflow

Validated requirements include:

- CSS Grid
- Flexbox
- mobile-first design
- media query
- design system
- responsive width requirements
- GitHub repository submission
- ZIP project folder
- mobile screenshot
- desktop screenshot

### Production Validation

Validated with:

```text
Help me solve Assignment 2 in Web Programming.
```

### Status

**Complete**

---

## 3. Summary Agent

Nova can generate grounded study summaries from explicitly requested documents.

Features:

- complete document loading
- one-pass local summarization
- source verification
- duplicate filtering
- unsupported-claim rejection
- grounded study points
- source citations

The one-pass architecture was selected to provide a practical balance between:

- completeness
- grounding
- local CPU performance

### Production Validation

Validated with:

```text
Summarize Lecture 4 in Web Programming.
```

### Status

**Complete**

---

## 4. QCM Agent

Nova can generate grounded multiple-choice questions.

Features:

- explicit document targeting
- representative chunk selection
- Python candidate extraction
- small local LLM prompt
- exact answer resolution
- deterministic answer verification
- unsupported-question rejection
- source citations

The current V1 question style prioritizes grounding over creative wording.

### Production Validation

Validated with:

```text
Make me 5 QCM questions about Lecture 4 in Web Programming.
```

### Status

**Complete**

---

## 5. Mock Exam Agent

Nova can generate a grounded 12-question mock exam.

Current structure:

```text
Section A
5 Multiple Choice questions

Section B
4 Short Answer questions

Section C
3 Applied questions
```

Features:

- grounded QCM section
- grounded Short Answer section
- grounded Applied section
- evidence reuse prevention
- document diversity
- unified source registry
- consistent citations
- only actually cited chunks displayed in the source panel

### Production Validation

Validated with:

```text
Create a mock exam for Web Programming.
```

### Status

**Complete**

---

# V1 Streamlit Interface

Nova V1 includes a working Streamlit application.

Entry point:

```text
src/app.py
```

Launch command:

```powershell
streamlit run src/app.py
```

Current interface features:

- chat interface
- conversation history
- automatic course detection
- manual course selection
- indexed chunk count
- production database information
- source viewer
- conversation reset

### Status

**Complete**

---

# V1 Performance Optimization

Several optimizations were introduced during production testing.

## Fast Intent Routing

Most obvious requests are classified with Python instead of the local LLM.

## Fast Course Detection

Explicit course names and short names are detected deterministically.

## Targeted Semantic Retrieval

Questions referencing a specific document retrieve only the best chunks from that document.

## One-Pass Summarization

The Summary Agent uses one main LLM generation pass instead of multiple expensive passes.

## Reduced QCM Context

Python reduces QCM source material before invoking the local model.

## Reduced Source Panels

Agents display only relevant or actually cited source chunks where possible.

### Status

**Complete**

---

# V1 Production Validation

All five core academic workflows have been tested through the production Streamlit interface.

```text
Course Q&A   ✅
Homework     ✅
Summary      ✅
QCM          ✅
Mock Exam    ✅
```

The production database contains:

```text
111 indexed Web Programming chunks
```

### Status

**Complete**

---

# V1 Final Cleanup

Current cleanup tasks:

- update README
- update roadmap
- update architecture documentation
- remove outdated development descriptions
- review development entry points
- verify requirements
- verify repository structure
- perform final V1 code review
- record final V1 milestone

### Status

**In progress**

---

# Nova V2 — Advanced Academic Assistant

## Goal

Expand Nova beyond the first five core academic workflows.

Potential V2 capabilities include:

---

## Coding Agent

Support areas such as:

- C++
- Python
- HTML
- CSS
- JavaScript
- SQL
- NoSQL
- algorithms
- debugging
- Git
- code explanation

Possible capabilities:

```text
Explain code
Debug code
Review assignments
Generate practice problems
Check complexity
Help with Git workflows
```

---

## Project Agent

Track academic projects including:

- project requirements
- milestones
- tasks
- decisions
- deliverables
- professor instructions
- progress

---

## Verification Agent

Provide an additional validation layer for important academic outputs.

Potential checks:

- missing requirements
- unsupported claims
- assignment compliance
- citation problems
- calculation errors
- incomplete answers
- code issues

---

## Academic Memory

Potential capabilities:

- track completed topics
- track quiz performance
- identify weak topics
- identify strong topics
- remember common mistakes
- track revision progress

---

## QCM Improvements

Potential upgrades:

- more natural question wording
- conceptual MCQs
- scenario questions
- difficulty levels
- topic-specific QCM generation
- automatic answer hiding
- quiz scoring
- performance tracking

---

## Mock Exam Improvements

Potential upgrades:

- configurable number of questions
- configurable question types
- difficulty selection
- timed exam mode
- hidden answer key
- separate correction mode
- professor-specific exam styles
- automatic grading

---

## User Interface Improvements

Potential improvements:

- better formatting
- dedicated course dashboard
- agent selection controls
- separate quiz mode
- separate exam mode
- source navigation
- status indicators
- processing progress
- richer error messages

---

# Nova V3 — University Integrations

## Goal

Reduce manual university information management by connecting Nova to supported university services.

Potential integrations include:

### Microsoft Teams

Possible capabilities:

- retrieve course channels
- retrieve announcements
- retrieve messages
- retrieve shared university files

### University Email

Possible capabilities:

- classify university email
- identify course
- detect assignments
- detect deadlines
- detect exams
- detect professor instructions

### Calendar

Possible capabilities:

- assignment deadlines
- exam dates
- university events
- study schedules

External actions should follow the principle of least privilege and require appropriate user authorization.

---

# Nova V4 — Moodle and Academic Automation

## Goal

Synchronize university information automatically when supported by official APIs.

Preferred Moodle integration:

```text
Moodle Web Services / official Moodle API
```

Potential capabilities:

- retrieve courses
- retrieve documents
- retrieve assignments
- retrieve deadlines
- retrieve announcements
- retrieve resources
- retrieve grades where permitted

Example:

```text
New Moodle File
↓
Retrieve
↓
Identify Course
↓
Process
↓
Chunk
↓
Embed
↓
Store
↓
Update Nova Knowledge Base
```

---

# Nova V5 — Adaptive University Operating System

## Goal

Transform Nova from a course assistant into an adaptive academic operating system.

Potential capabilities include:

---

## Study Planner

Create study schedules based on:

- exams
- deadlines
- available time
- course difficulty
- weak topics
- previous quiz performance

---

## Adaptive Practice

Example:

```text
CSS Grid        92%
Flexbox         85%
Git             68%
CSS Specificity 52%
```

Nova could generate more practice for weaker topics.

---

## Event-Driven Academic Workflows

Example:

```text
New assignment detected
↓
Analyze requirements
↓
Create tasks
↓
Track progress
↓
Prepare submission checklist
```

Another example:

```text
Exam announced
↓
Build revision plan
↓
Generate practice
↓
Track performance
↓
Adapt later practice
```

---

## Dashboard

Potential dashboard sections:

- today's tasks
- upcoming deadlines
- upcoming exams
- course progress
- weak topics
- recent university updates
- revision progress
- quiz performance

---

# Longer-Term Possibilities

Possible future capabilities include:

- mobile application
- voice assistant
- notifications
- flashcards
- spaced repetition
- advanced research workflows
- professor-specific exam models
- semester analytics
- grade analytics
- multiple local models
- optional cloud models
- improved offline operation
- collaborative project support

These features should only be added when they provide a clear benefit.

---

# Development Rules

Nova development follows these principles:

1. Do not add major complexity before the existing version is stable.
2. Ground academic answers in actual university material.
3. Keep different courses isolated correctly.
4. Prefer professor and official course material for course-specific questions.
5. Use deterministic verification whenever practical.
6. Reject unsupported information rather than presenting it as fact.
7. Avoid unnecessary LLM calls.
8. Keep local CPU workloads reasonable.
9. Keep agents modular.
10. Maintain one shared university knowledge base.
11. Keep private academic data outside Git.
12. Record major architecture decisions.
13. Validate important workflows through the real application.
14. Prioritize reliability and usefulness over feature count.