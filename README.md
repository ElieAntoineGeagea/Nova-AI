# Nova AI

Nova AI is a personal university AI assistant designed to help with studying, assignments, course questions, revision, QCM / MCQ practice, mock exams, and academic organization.

Nova is built as a local, course-aware AI system that uses indexed university material as its primary source of truth.

---

## Current Status

**Nova AI V1 is operational.**

The current version includes:

- Streamlit chat interface
- Multi-course configuration
- Local course document processing
- PDF text extraction
- Vision fallback for image-only PDFs
- Local embeddings
- Persistent vector database
- Course-aware retrieval
- Explicit document targeting
- Fast deterministic intent routing
- Nova Orchestrator
- Homework Agent
- Summary Agent
- QCM Agent
- Mock Exam Agent
- Grounded answers with source citations
- Deterministic verification for important generated content
- Duplicate-ingestion protection
- Production ingestion pipeline

All five main Nova V1 workflows have been validated through the production Streamlit interface.

---

# V1 Workflows

## 1. Course Q&A

Nova can answer questions using indexed course material.

Example:

```text
What is Flexbox according to Lecture 4 in Web Programming?
```

Nova:

1. identifies the request as course Q&A
2. determines the relevant course
3. detects an explicit lecture, assignment, or syllabus when present
4. restricts retrieval to the requested document when appropriate
5. performs semantic retrieval inside that document
6. sends only the most relevant chunks to the answer model
7. generates an answer using only the retrieved material
8. attaches source citations

For explicit lecture questions, Nova does not send the entire lecture to the answer model.

Example:

```text
Lecture 4
↓
15 indexed chunks
↓
semantic ranking inside Lecture 4
↓
5 most relevant chunks
↓
grounded answer
```

This improves response speed while preserving document isolation.

---

## 2. Homework Agent

Nova can analyze indexed assignments and help the student understand what must be completed.

Example:

```text
Help me solve Assignment 2 in Web Programming.
```

When an explicit assignment is mentioned, Nova isolates the corresponding assignment document.

For short assignment documents, Nova loads the entire assignment instead of selecting only a few semantic chunks.

This prevents important requirements from being missed.

The Homework Agent preserves:

- technical requirements
- assignment instructions
- submission requirements
- required files
- repository requirements
- ZIP requirements
- screenshot requirements
- professor-specified constraints

Requirements are checked against the retrieved source material before being presented as grounded requirements.

For Web Programming Assignment 2, Nova successfully preserved requirements including:

- CSS Grid
- Flexbox
- mobile-first design
- media queries
- design-system consistency
- layout behavior between 320px and 1440px
- GitHub repository submission
- zipped project folder submission
- mobile screenshot
- desktop screenshot

---

## 3. Summary Agent

Nova can summarize an explicitly requested lecture or assignment.

Example:

```text
Summarize Lecture 4 in Web Programming.
```

The Summary Agent:

- identifies the requested document
- loads the complete indexed document
- performs one local summarization pass
- verifies generated study points against actual source text
- removes near-duplicate ideas using Python
- removes unsupported points
- preserves source citations

The summarization pipeline intentionally uses one model pass to balance:

- completeness
- grounding
- response time

Example:

```text
Complete Lecture
↓
One local LLM summary pass
↓
Python evidence verification
↓
Python duplicate filtering
↓
Grounded study summary
```

---

## 4. QCM Agent

Nova can generate grounded multiple-choice questions from indexed course material.

Example:

```text
Make me 5 QCM questions about Lecture 4 in Web Programming.
```

The QCM Agent:

- detects explicit lecture, assignment, and syllabus references
- restricts generation to the requested document
- selects representative chunks across the document
- extracts useful exact statements with Python
- reduces them to a small candidate set
- performs one lightweight local model call
- generates answer phrases and distractors
- resolves answers back to exact source wording
- verifies questions deterministically
- rejects unsupported generated facts
- attaches source citations

The current QCM format is intentionally conservative and grounding-focused.

Questions are generally based on completing an exact course statement.

This provides stronger reliability for V1.

---

## 5. Mock Exam Agent

Nova can generate a complete grounded practice exam using indexed course material.

Example:

```text
Create a mock exam for Web Programming.
```

The current mock exam contains:

### Section A — Multiple Choice

5 questions

### Section B — Short Answer

4 questions

### Section C — Applied Questions

3 questions

Total:

```text
12 questions
```

The Mock Exam Agent:

- generates grounded QCM questions
- selects grounded Short Answer material
- selects grounded Applied questions
- avoids reusing the same evidence where possible
- prefers different source documents for better topic diversity
- maintains one consistent citation registry for the entire exam
- displays only sources actually cited in the exam

During production validation, the source panel was reduced from:

```text
111 sources
```

to:

```text
8 actually used sources
```

This prevents citation collisions and makes exam sources much easier to inspect.

---

# High-Level Architecture

Nova currently follows this structure:

```text
University Course Files
        ↓
Document Processing
        ↓
Text Extraction
        ↓
Vision Fallback if Required
        ↓
Chunking
        ↓
Local Embeddings
        ↓
Persistent Nova Database
        ↓
Course-Aware Retrieval
        ↓
Nova Orchestrator
        ↓
Specialized Agent
        ↓
Grounding / Verification
        ↓
Streamlit Interface
```

---

# Nova Orchestrator

Nova uses one central orchestrator to route user requests.

Current supported intents are:

```text
course_qa
homework
summary
qcm
mock_exam
```

The Orchestrator first attempts deterministic Python routing.

Examples:

```text
"Summarize Lecture 4..."
→ summary
```

```text
"Make me 5 QCM questions..."
→ qcm
```

```text
"Create a mock exam..."
→ mock_exam
```

```text
"What is Flexbox..."
→ course_qa
```

The local language model is only used as an intent-classification fallback when deterministic routing cannot confidently classify the request.

This significantly reduces unnecessary local inference.

---

# Course Routing

Nova also performs deterministic course detection when possible.

If a request explicitly contains a course name or course short name, Nova can select the course without an LLM call.

Example:

```text
What is Flexbox according to Lecture 4 in Web Programming?
```

Nova can determine:

```text
Intent:
course_qa

Course:
web-programming

Document:
lecture-04
```

without using the language model for those routing steps.

---

# Knowledge Base

Nova uses a persistent local database:

```text
data/processed/nova.db
```

The database stores indexed chunks and their embeddings.

Indexed chunks contain information such as:

- course ID
- document ID
- page number
- chunk index
- chunk ID
- extracted text
- embedding

The production database is private local data and is not committed to Git.

---

# Current Production Knowledge Base

The first fully indexed Nova production course is:

```text
Web Programming
```

The indexed Web Programming material contains:

- 6 lecture PDFs
- 2 assignment PDFs
- 1 syllabus PDF

Total:

```text
9 documents
115 PDF pages
111 indexed chunks
```

The six lecture PDFs required local vision processing because they did not contain usable text layers.

The assignments and syllabus contained extractable text.

---

# Registered Courses

Nova currently has course configuration for:

- Data Structures and Algorithms
- Web Programming
- Analyse de projet
- NoSQL
- Architecture des ordinateurs
- AI
- Innovation Thinking
- Ethique et entreprise
- Natural Language Processing

Only Web Programming has been fully production-indexed so far.

Other courses can be populated later using the same ingestion system.

---

# Document Processing

Nova supports two PDF processing paths.

## Text-Based PDFs

If a PDF contains a usable text layer:

```text
PDF
↓
Text extraction
↓
Page processing
↓
Chunking
↓
Embeddings
↓
nova.db
```

---

## Image-Only PDFs

If a PDF does not contain usable text:

```text
PDF
↓
Render pages
↓
Local vision processing
↓
Structured text extraction
↓
Chunking
↓
Embeddings
↓
nova.db
```

Vision processing is considerably slower than normal text extraction because each page must be processed locally by the vision model.

However, this normally happens only once during ingestion.

---

# Vision Processing

Nova currently uses:

```text
qwen2.5vl:3b
```

through Ollama for local vision processing.

The vision pipeline can extract slide information such as:

- title
- body text
- code
- instructional visual information

Vision processing progress is reported page-by-page during ingestion.

Example:

```text
Text layer unavailable.
Rendering PDF pages...
Pages to process: 18

Processing page 1/18...
Page 1 completed.

Processing page 2/18...
Page 2 completed.

...

Vision processing complete.
```

---

# Local Embeddings

Nova currently uses:

```text
embeddinggemma
```

through Ollama for embeddings.

The current embedding dimension is:

```text
768
```

Embeddings are generated locally.

No cloud embedding API is required for the current V1 pipeline.

---

# Duplicate Ingestion Protection

Nova prevents already indexed documents from being processed repeatedly.

The production ingestion system uses stable document IDs.

Before ingesting a document, Nova checks whether chunks for that document already exist.

Example:

```text
Document already indexed
↓
Skip processing
↓
No duplicate chunks saved
```

A forced reprocessing option remains available for development when needed.

---

# Production Ingestion Pipeline

Nova includes a production ingestion layer for moving course documents into the permanent knowledge base.

The process is:

```text
Discover course documents
↓
Check document identity
↓
Check for existing indexed chunks
↓
Process document
↓
Extract text or use vision
↓
Create chunks
↓
Generate embeddings
↓
Save to nova.db
```

The permanent database path is defined through:

```text
src/nova/app_config.py
```

---

# Retrieval

Nova uses course-aware retrieval.

For general questions:

```text
Question
↓
Determine course
↓
Semantic search inside course
↓
Top relevant chunks
↓
Answer generation
```

For explicit document questions:

```text
Question mentions Lecture 4
↓
Determine course
↓
Restrict candidate chunks to Lecture 4
↓
Semantic ranking inside Lecture 4
↓
Top relevant chunks
↓
Answer generation
```

This prevents unrelated course documents from contaminating explicit document questions.

---

# Source Grounding

Grounding is a core Nova design principle.

For Course Q&A:

- every factual claim must have a valid source label

For Homework:

- assignment requirements are checked against retrieved source evidence

For Summaries:

- unsupported study points are removed

For QCMs:

- answers must resolve back to exact source wording

For Mock Exams:

- every question section uses mapped source metadata
- one consistent exam-wide citation registry is used

Nova should prefer returning less information over presenting unsupported information as course fact.

---

# Local AI

Nova currently uses Ollama for local AI inference.

Current model:

```text
qwen2.5vl:3b
```

Current embedding model:

```text
embeddinggemma
```

This allows Nova V1 to run its core academic workflows without requiring a cloud AI API.

---

# Performance Optimizations

Several optimizations were added during production testing.

## Fast Intent Routing

Before:

```text
User Question
↓
LLM Intent Classification
↓
Agent
```

Now:

```text
User Question
↓
Python Intent Classification
↓
Agent
```

The LLM is used only as a fallback.

---

## Fast Course Routing

Explicit course names and short names are detected with Python.

---

## Targeted RAG

Explicit document questions retrieve only the best relevant chunks from that document.

---

## Optimized Summary Generation

Summaries use one model pass instead of multiple expensive passes.

---

## Optimized QCM Generation

Python reduces the amount of course material before sending a small candidate set to the model.

---

## Reduced Source Lists

Only relevant sources are displayed where possible.

The Mock Exam Agent, for example, reduced its source panel from all 111 course chunks to only the chunks actually cited.

---

# Streamlit Interface

Nova uses Streamlit as its V1 application interface.

Run Nova from the repository root:

```powershell
streamlit run src/app.py
```

Nova normally opens at:

```text
http://localhost:8501
```

The V1 interface contains:

- chat input
- conversation history
- automatic course detection
- manual course selection
- permanent database connection
- indexed chunk count
- expandable source citations
- conversation reset

---

# Development Test Entry Point

The repository also contains:

```text
src/main.py
```

This is currently used as a development/test harness for backend validation.

The real interactive V1 application is:

```text
src/app.py
```

---

# Project Structure

```text
Nova-AI/
│
├── config/
│   ├── courses.yaml
│   ├── document-types.yaml
│   └── document-metadata-template.yaml
│
├── data/
│   ├── raw/
│   │   └── courses/
│   ├── processed/
│   ├── uploads/
│   └── private/
│
├── docs/
│   ├── architecture.md
│   ├── chatgpt-project-instructions.md
│   ├── data-organization.md
│   ├── decisions.md
│   ├── metadata-schema.md
│   ├── roadmap.md
│   ├── setup-log.md
│   ├── source-inventory.md
│   └── source-policy.md
│
├── src/
│   ├── app.py
│   ├── main.py
│   │
│   └── nova/
│       ├── __init__.py
│       ├── answer_generator.py
│       ├── app_config.py
│       ├── chunk_manager.py
│       ├── course_manager.py
│       ├── course_router.py
│       ├── document_manager.py
│       ├── document_processor.py
│       ├── document_reader.py
│       ├── embedding_manager.py
│       ├── homework_agent.py
│       ├── ingestion_manager.py
│       ├── metadata_manager.py
│       ├── mock_exam_agent.py
│       ├── orchestrator.py
│       ├── pdf_renderer.py
│       ├── production_ingestion.py
│       ├── qcm_agent.py
│       ├── rag_service.py
│       ├── retrieval_manager.py
│       ├── source_selector.py
│       ├── summarizer_agent.py
│       ├── vector_store.py
│       └── vision_processor.py
│
├── .gitignore
├── README.md
└── requirements.txt
```

---

# Data Organization

Private academic course documents are stored under:

```text
data/raw/courses/
```

Each course can contain categories such as:

```text
lectures/
assignments/
labs/
projects/
past-exams/
professor-material/
personal-notes/
```

Processed output is stored under:

```text
data/processed/
```

The permanent Nova database is stored there as well.

Private academic files are intentionally excluded from Git.

---

# Source Priority Policy

For course-specific requests, Nova should prioritize information in this order:

1. Official course material
2. Professor instructions
3. Official university information
4. Personal notes and previous work
5. Trusted academic or technical sources
6. General web information

Professor requirements should not be silently replaced by generic advice.

---

# Security

Secrets and private academic data must not be committed to the repository.

Examples include:

- API keys
- access tokens
- passwords
- database credentials
- Microsoft client secrets
- Moodle tokens
- `.env` files
- private university documents
- generated local databases

Nova's `.gitignore` is designed to keep private academic data and local runtime data outside Git.

---

# Current Technology Stack

## Interface

```text
Streamlit
```

## Language

```text
Python
```

## Local Model Runtime

```text
Ollama
```

## Vision / Current Local LLM

```text
qwen2.5vl:3b
```

## Embeddings

```text
embeddinggemma
```

## PDF Processing

```text
pypdf
PyMuPDF
```

## Configuration

```text
PyYAML
python-dotenv
```

Other installed project dependencies include:

```text
FastAPI
Uvicorn
OpenAI
LangGraph
Pydantic
```

Some of these are intended for later Nova development and are not necessarily used by every V1 workflow yet.

---

# V1 Production Validation

All five core production workflows have been tested through the real Streamlit interface.

```text
Course Q&A   ✅
Homework     ✅
Summary      ✅
QCM          ✅
Mock Exam    ✅
```

## Course Q&A

Validated with:

```text
What is Flexbox according to Lecture 4 in Web Programming?
```

## Homework

Validated with:

```text
Help me solve Assignment 2 in Web Programming.
```

## Summary

Validated with:

```text
Summarize Lecture 4 in Web Programming.
```

## QCM

Validated with:

```text
Make me 5 QCM questions about Lecture 4 in Web Programming.
```

## Mock Exam

Validated with:

```text
Create a mock exam for Web Programming.
```

---

# V1 Current Capabilities

Nova V1 can currently:

- manage configured university courses
- process text-based PDFs
- process image-only lecture PDFs
- extract lecture content using local vision
- create chunks
- generate local embeddings
- persist indexed knowledge
- prevent duplicate ingestion
- retrieve information by course
- target explicit documents
- answer grounded academic questions
- analyze assignment requirements
- generate study summaries
- generate grounded QCMs
- generate 12-question mock exams
- display source citations
- operate through a Streamlit interface

---

# Current Limitations

Nova V1 is intentionally limited.

Current limitations include:

- only Web Programming is fully indexed in the production database
- local CPU inference can be slower than cloud LLM services
- the current QCM style is intentionally conservative
- conversation history exists only for the active Streamlit session
- there is no academic performance memory yet
- there is no weak-topic tracking yet
- there is no automatic study planner yet
- there is no Coding Agent yet
- there is no Project Agent yet
- there is no automatic Moodle synchronization yet
- external university integrations have not been added yet

These are future development areas rather than blockers for the current core V1 system.

---

# Future Development

Potential future Nova phases include:

## Advanced Academic Agents

- Coding Agent
- Project Agent
- Research Agent
- Verification Agent

## Academic Memory

- quiz performance tracking
- strong-topic tracking
- weak-topic tracking
- mistake history
- revision progress

## Study Planning

- exam planning
- deadline planning
- revision schedules
- adaptive study recommendations

## Adaptive Practice

- weak-topic QCM generation
- spaced repetition
- automatic flashcards
- professor-specific exam preparation

## University Integrations

Potential future integrations include:

- Microsoft Teams
- university email
- Moodle
- calendar
- cloud storage

These integrations should be added only when they provide a clear benefit and can be implemented reliably.

---

# Development Principles

Nova is developed incrementally.

Core principles:

1. Ground academic answers in actual university material.
2. Keep different courses isolated correctly.
3. Prefer official course sources over generic information.
4. Use deterministic verification whenever possible.
5. Reject unsupported claims rather than presenting them as facts.
6. Avoid unnecessary LLM calls.
7. Keep local inference workloads reasonable.
8. Keep agents modular.
9. Use a shared university knowledge base.
10. Keep private academic data outside Git.
11. Test every major workflow before adding more complexity.
12. Record important architecture decisions and milestones.
13. Keep the code understandable and maintainable.
14. Prioritize reliability over feature count.

---

# Documentation

Detailed project documentation is available under:

```text
docs/
```

Important documentation includes:

- `architecture.md`
- `roadmap.md`
- `source-policy.md`
- `setup-log.md`
- `decisions.md`
- `metadata-schema.md`
- `data-organization.md`
- `source-inventory.md`
- `chatgpt-project-instructions.md`

---

# Nova AI V1

Nova AI V1 now has:

```text
A production knowledge base
+
Course-aware RAG
+
A central Orchestrator
+
Five validated academic workflows
+
Local document processing
+
Local embeddings
+
Grounded source citations
+
A functional Streamlit interface
```

Nova AI is being developed as a reliable personal university AI system with course grounding, local processing, modular agents, and transparent source usage at its core.