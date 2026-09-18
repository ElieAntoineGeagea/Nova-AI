# Nova AI Roadmap

This roadmap defines the planned development phases of Nova AI.

The goal is to build Nova incrementally, keeping every version useful and testable before adding more complexity.

---

## Phase 0 — Project Foundation

### Goal

Prepare the project before writing application code.

### Tasks

- Create GitHub repository
- Create local project structure
- Configure `.gitignore`
- Create `.env.example`
- Define security rules
- Define architecture
- Define source priority policy
- Create setup log
- Create decision log
- Prepare development roadmap
- Connect relevant ChatGPT plugins
- Organize university sources

### Status

In progress.

---

# Nova V1 — Core University Assistant

## Goal

Build a working local university AI assistant using manually uploaded course documents.

## Features

### Course Management

Nova should support multiple university courses.

Each course should have information such as:

- course name
- semester
- professor
- course code
- documents
- assignments
- metadata

### Manual Document Upload

Supported university documents may include:

- PDFs
- PowerPoints
- notes
- assignment instructions
- previous exams

### Document Processing

Nova should:

1. receive a document
2. identify its course
3. extract its content
4. divide the content into useful chunks
5. attach metadata
6. generate embeddings
7. store the information

### Course-Aware RAG

Nova should retrieve relevant information from the correct course before answering.

### Nova Orchestrator

The first orchestrator should determine:

- task type
- course
- relevant documents
- required specialist agent

### Initial Agents

V1 should include:

- Homework Agent
- Revision Agent
- QCM Agent

### Basic Interface

Initial interface may use Streamlit.

### V1 Success Criteria

Nova V1 should be able to:

- accept course files
- organize them by course
- answer questions using course material
- generate revision sheets
- generate QCMs
- explain homework
- avoid mixing unrelated courses

---

# Nova V2 — Advanced Academic Agents

## Goal

Expand Nova beyond basic question answering.

## Features

### Coding Agent

Support:

- C++
- Python
- Web Programming
- SQL
- NoSQL
- algorithms
- debugging
- Git

### Project Agent

Track:

- project requirements
- tasks
- progress
- decisions
- files
- deadlines

### Mock Exam Agent

Generate realistic exams from course material.

### Verification Agent

Check important outputs for:

- correctness
- missing requirements
- citation problems
- calculation errors
- code issues

### Academic Memory

Track useful learning information such as:

- weak topics
- strong topics
- quiz performance
- completed material
- common mistakes

---

# Nova V3 — Microsoft / Email Integration

## Goal

Reduce manual input by connecting Nova to university communication systems.

## Integrations

### Microsoft Teams

Potential capabilities:

- read course channels
- retrieve announcements
- retrieve messages
- retrieve shared files
- identify relevant course information

### University Email

Potential capabilities:

- classify university emails
- identify course
- extract deadlines
- detect exams
- detect assignments
- detect professor instructions

### Email Classification

Example:

Incoming Email

↓

University related?

↓

Course

↓

Type:

- assignment
- deadline
- exam
- project
- administrative
- announcement

---

# Nova V4 — Moodle and University Automation

## Goal

Automatically synchronize academic information.

## Moodle

Preferred integration:

Moodle Web Services / official API.

Potential capabilities:

- courses
- documents
- assignments
- deadlines
- announcements
- grades
- resources

### Automatic Ingestion

Example:

New Moodle file

↓

Download

↓

Identify course

↓

Extract content

↓

Chunk

↓

Add metadata

↓

Generate embeddings

↓

Store

↓

Update knowledge base

### Calendar Integration

Nova should understand:

- exam dates
- assignment deadlines
- university events
- study schedules

---

# Nova V5 — Adaptive University Operating System

## Goal

Transform Nova from an assistant into an adaptive academic operating system.

## Features

### Study Planner

Create study schedules based on:

- upcoming exams
- deadlines
- available time
- weak topics
- previous quiz performance

### Adaptive QCM

Generate more questions from weak topics.

Example:

CSS Grid — 92%

Flexbox — 85%

Git — 68%

CSS Specificity — 52%

Nova should automatically emphasize weaker topics.

### Event-Driven Workflows

Examples:

New assignment detected

↓

Analyze requirements

↓

Create project tasks

↓

Update planner

Another example:

Exam announced

↓

Build revision schedule

↓

Generate daily practice

↓

Track performance

↓

Adapt future practice

### Dashboard

Potential dashboard sections:

- Today's tasks
- Upcoming deadlines
- Upcoming exams
- Course progress
- Weak topics
- Recent university updates
- Moodle sync status
- Teams sync status
- Email sync status

---

# Future Possibilities

Possible features after V5:

- mobile application
- voice assistant
- notifications
- automatic lecture summaries
- professor-specific exam models
- grade analytics
- semester performance analysis
- advanced research workflows
- collaborative project support
- automatic flashcards
- spaced repetition
- local/offline document processing
- multiple LLM providers

These features should only be added when there is a clear benefit.

---

# Development Rule

Do not move to a more advanced Nova version until the previous version is stable enough to be genuinely useful.

Reliability and organization are more important than adding as many features as possible.