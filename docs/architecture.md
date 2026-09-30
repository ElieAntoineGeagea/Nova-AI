# Nova AI Architecture

## 1. Project Purpose

Nova AI is a personal university AI assistant designed to support:

- course questions
- homework
- assignments
- revision
- summaries
- QCM / MCQ practice
- mock exams
- course organization
- future academic automation

Nova is designed around one core principle:

> Course-specific answers should be grounded in the user's actual university material whenever possible.

---

# 2. Current V1 Architecture

Nova V1 currently follows this high-level architecture:

```text
University Course Files
        ↓
Document Processing Layer
        ↓
Text Extraction / Vision Fallback
        ↓
Chunking
        ↓
Local Embeddings
        ↓
Persistent SQLite Knowledge Base
        ↓
Course-Aware Retrieval
        ↓
Nova Orchestrator
        ↓
Specialized Academic Agent
        ↓
Grounding / Verification
        ↓
Streamlit Interface
```

The current system is local-first.

Core V1 functions do not require a cloud AI API.

---

# 3. Current Technology Stack

## Language

```text
Python
```

## User Interface

```text
Streamlit
```

Main entry point:

```text
src/app.py
```

## Local Model Runtime

```text
Ollama
```

## Current Local Language / Vision Model

```text
qwen2.5vl:3b
```

## Embedding Model

```text
embeddinggemma
```

## Persistent Database

```text
SQLite
```

Database file:

```text
data/processed/nova.db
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

---

# 4. Repository Architecture

```text
Nova-AI/
│
├── config/
│
├── data/
│   ├── raw/
│   ├── processed/
│   ├── uploads/
│   └── private/
│
├── docs/
│
├── src/
│   ├── app.py
│   ├── main.py
│   │
│   └── nova/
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
├── README.md
└── requirements.txt
```

---

# 5. Data Layer

Nova separates source data from processed data.

## Raw Course Data

Course files are organized under:

```text
data/raw/courses/
```

Each course may contain:

```text
lectures/
assignments/
labs/
projects/
past-exams/
professor-material/
personal-notes/
```

Raw university files are private and are not committed to Git.

---

## Processed Data

Processed output is stored under:

```text
data/processed/
```

This includes:

- Nova's persistent database
- rendered PDF pages
- generated processing metadata

---

# 6. Application Configuration

Central application paths are defined in:

```text
src/nova/app_config.py
```

Important paths include:

```text
PROJECT_ROOT
DATA_ROOT
RAW_DATA_ROOT
PROCESSED_DATA_ROOT
COURSES_ROOT
NOVA_DATABASE_PATH
RENDERED_ROOT
```

The main production database is:

```text
data/processed/nova.db
```

---

# 7. Course Management

Course configuration is stored centrally.

The `CourseManager` loads configured courses and exposes active courses to the rest of Nova.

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

Only Web Programming is fully production-indexed at the current V1 stage.

---

# 8. Document Processing Layer

Nova can process both text-based and image-only PDFs.

## Text-Based PDF Flow

```text
PDF
↓
Document Reader
↓
Text extraction
↓
Document Processor
↓
Chunk Manager
↓
Embedding Manager
↓
Vector Store
```

---

## Image-Only PDF Flow

If no useful text layer is available:

```text
PDF
↓
PDF Renderer
↓
Page images
↓
Vision Processor
↓
Structured extracted text
↓
Document Processor
↓
Chunk Manager
↓
Embedding Manager
↓
Vector Store
```

The current vision model is:

```text
qwen2.5vl:3b
```

Vision processing is slower than text extraction because each page must be processed locally.

---

# 9. Vision Processing

The `VisionProcessor` uses Ollama to extract structured information from rendered PDF pages.

The extracted structure can contain:

- page title
- body text
- code
- instructional visual information

Vision ingestion reports progress such as:

```text
Text layer unavailable.
Rendering PDF pages...
Pages to process: 18

Processing page 1/18...
Page 1 completed.
```

This makes long local ingestion tasks easier to monitor.

---

# 10. Chunking

The `ChunkManager` converts processed document content into smaller retrieval units.

Each stored chunk includes metadata such as:

- chunk ID
- course ID
- document ID
- page number
- chunk index
- text
- embedding

Chunk metadata allows Nova to preserve document and page traceability.

---

# 11. Embedding Layer

The `EmbeddingManager` generates embeddings locally through Ollama.

Current model:

```text
embeddinggemma
```

Current embedding dimension:

```text
768
```

Embeddings are stored with each chunk in the persistent database.

---

# 12. Persistent Vector Store

Nova V1 uses a custom SQLite-backed vector store.

Implementation:

```text
src/nova/vector_store.py
```

Database:

```text
data/processed/nova.db
```

The SQLite table stores:

```text
chunk_id
course_id
document_id
page_number
chunk_index
text
embedding
```

Embeddings are stored as serialized JSON vectors.

Current supported operations include:

- save one chunk
- save multiple chunks
- retrieve all chunks
- retrieve chunks by course
- retrieve chunks by document
- count total chunks
- count chunks by document
- check whether a document already exists

Semantic similarity is currently calculated in Python rather than by the database itself.

---

# 13. Duplicate Ingestion Protection

Nova uses stable document IDs to prevent accidental duplicate ingestion.

The production ingestion pipeline checks:

```text
Does this document already exist?
```

If yes:

```text
Skip ingestion
```

If no:

```text
Process
↓
Embed
↓
Store
```

This avoids repeatedly processing slow image-based lectures.

---

# 14. Production Ingestion Layer

The production ingestion system is implemented in:

```text
src/nova/production_ingestion.py
```

Its role is to:

- discover course documents
- determine document identity
- identify whether a document is already indexed
- process new documents
- create chunks
- generate embeddings
- save the chunks in the permanent database

Current production flow:

```text
Course Document
↓
Document Discovery
↓
Stable Document ID
↓
Duplicate Check
↓
Document Processing
↓
Chunking
↓
Embedding
↓
SQLite Vector Store
```

---

# 15. Retrieval Architecture

Nova currently performs semantic retrieval in Python.

Main component:

```text
RetrievalManager
```

Retrieval flow:

```text
User query
↓
Generate query embedding
↓
Load candidate chunks
↓
Cosine similarity
↓
Rank chunks
↓
Select top results
```

---

# 16. Course-Aware Retrieval

Course isolation is a core architecture rule.

For a Web Programming request:

```text
User question
↓
Course Router
↓
web-programming
↓
Search only Web Programming chunks
```

This prevents unrelated course material from contaminating answers.

---

# 17. Explicit Document Targeting

Nova detects explicit document references such as:

```text
Lecture 4
Assignment 2
Syllabus
```

When an explicit document is referenced:

```text
Course
↓
Requested document
↓
Relevant chunks inside that document
↓
Answer
```

Different agents use different document strategies.

---

## Course Q&A

For normal questions about a specific lecture:

```text
Requested Lecture
↓
All lecture chunks available
↓
Semantic ranking
↓
Top relevant chunks
↓
Answer Generator
```

This improves speed and reduces irrelevant context.

---

## Homework Agent

For explicit assignments:

```text
Requested Assignment
↓
Load complete assignment
↓
Homework analysis
```

Assignments are short enough that using the whole document reduces the risk of missing requirements.

---

## Summary Agent

For summaries:

```text
Requested document
↓
Load complete document
↓
One local summarization pass
↓
Python verification
↓
Duplicate filtering
```

A summary intentionally reads the whole requested document.

---

## QCM Agent

For QCM generation:

```text
Requested document
↓
Representative chunks
↓
Python candidate extraction
↓
Small LLM generation call
↓
Python grounding verification
```

---

# 18. Nova Orchestrator

The central orchestrator is implemented in:

```text
src/nova/orchestrator.py
```

The Orchestrator decides which academic workflow should handle the user's request.

Supported intents:

```text
course_qa
homework
summary
qcm
mock_exam
```

---

# 19. Fast Intent Routing

Nova originally used the local LLM for every intent decision.

That caused unnecessary latency.

Current approach:

```text
User Request
↓
Deterministic Python routing
↓
If clearly classified:
    route immediately
↓
Otherwise:
    LLM fallback
```

This significantly reduces unnecessary local inference.

---

# 20. Course Router

The `CourseRouter` first checks for explicit course information.

Examples:

```text
Web Programming
DSA
AI
NLP
```

If a course name or short name is explicitly present, the course is selected immediately.

Only ambiguous requests require an LLM fallback.

---

# 21. Course Q&A Architecture

Course Q&A uses:

```text
NovaOrchestrator
↓
RAGService
↓
CourseRouter
↓
RetrievalManager
↓
AnswerGenerator
```

The `AnswerGenerator` receives retrieved chunks and generates grounded factual claims.

Every accepted factual claim must cite one or more retrieved sources.

If the material is insufficient, Nova should not invent an answer.

---

# 22. Homework Agent Architecture

The Homework Agent is implemented in:

```text
src/nova/homework_agent.py
```

Its responsibilities include:

- detect assignment requests
- isolate explicitly referenced assignments
- preserve technical requirements
- preserve submission requirements
- separate requirements from suggestions
- attach source evidence
- flag unsupported requirements

For explicit assignment requests, unrelated course chunks should not be used.

---

# 23. Summary Agent Architecture

The Summary Agent is implemented in:

```text
src/nova/summarizer_agent.py
```

Current architecture:

```text
Complete requested document
↓
One local LLM pass
↓
Evidence verification in Python
↓
Near-duplicate filtering
↓
Final grounded summary
```

A previous multi-pass design was rejected because it caused excessive latency on the current local hardware.

---

# 24. QCM Agent Architecture

The QCM Agent is implemented in:

```text
src/nova/qcm_agent.py
```

The current V1 design prioritizes grounding.

Flow:

```text
Requested course/document
↓
Representative chunks
↓
Python extracts candidate statements
↓
Python reduces candidate set
↓
Local LLM chooses answer phrases and distractors
↓
Python resolves answer to source wording
↓
Question validation
↓
Final QCM
```

Unsupported questions are rejected.

---

# 25. Mock Exam Agent Architecture

The Mock Exam Agent is implemented in:

```text
src/nova/mock_exam_agent.py
```

The current mock exam contains:

```text
5 Multiple Choice
4 Short Answer
3 Applied
```

Total:

```text
12 questions
```

The Mock Exam Agent combines:

- QCM generation
- deterministic Short Answer selection
- deterministic Applied question selection

It also maintains one unified source registry for the entire exam.

This prevents citation collisions between different exam sections.

---

# 26. Grounding and Verification

Nova V1 uses several verification strategies.

## Course Q&A

Every factual claim must contain a valid retrieved source.

## Homework

Requirements must be supported by retrieved assignment material.

Unsupported requirements are not silently treated as professor requirements.

## Summary

Generated points are checked against source evidence.

Unsupported points are removed.

## QCM

Correct answers must resolve back to the original source statement.

## Mock Exam

Questions are linked to underlying source metadata and share one consistent citation registry.

---

# 27. Source Priority

For course-specific academic work, Nova should prioritize:

1. Official course material
2. Professor instructions
3. Official university information
4. Personal notes and previous work
5. Trusted academic or technical sources
6. General web information

Current V1 production workflows primarily use locally indexed university material.

---

# 28. Streamlit Interface

The production V1 interface is:

```text
src/app.py
```

Run with:

```powershell
streamlit run src/app.py
```

Current interface features:

- chat input
- conversation history
- automatic course detection
- manual course selection
- knowledge-base chunk count
- database status
- expandable source citations
- conversation reset

---

# 29. Streamlit Resource Caching

The application uses:

```python
@st.cache_resource
```

to avoid recreating Nova's backend objects on every Streamlit rerun.

This improves normal application responsiveness.

During development, changes to backend Python classes may require a full Streamlit restart so cached objects are recreated.

---

# 30. Current Production Data

The first fully production-indexed course is:

```text
Web Programming
```

Current indexed material:

```text
6 lectures
2 assignments
1 syllabus
```

Total:

```text
9 documents
115 PDF pages
111 chunks
```

---

# 31. Performance Strategy

Nova runs on local hardware, so minimizing unnecessary inference is important.

Current optimizations include:

- deterministic intent routing
- deterministic course detection
- explicit document targeting
- semantic ranking inside documents
- reduced QCM context
- one-pass summarization
- duplicate ingestion prevention
- source-list reduction
- Streamlit backend caching

---

# 32. Security and Privacy

Nova follows a local-first security model.

Private information should not be committed to Git.

This includes:

- university course files
- local databases
- `.env`
- API keys
- passwords
- access tokens
- Microsoft credentials
- Moodle credentials

The project uses `.gitignore` to protect private academic and runtime data.

---

# 33. Permission Model

Future external integrations should follow least privilege.

Possible permission levels:

## Level 1 — Read

Nova may read approved academic information.

## Level 2 — Create Locally

Nova may create:

- revision material
- QCMs
- notes
- plans
- draft work

## Level 3 — Prepare External Actions

Nova may prepare:

- messages
- emails
- files
- submission drafts

## Level 4 — Execute External Actions

External actions should require appropriate authorization and user control.

Examples:

- sending email
- submitting files
- changing university systems

---

# 34. Current V1 Status

Validated workflows:

```text
Course Q&A   ✅
Homework     ✅
Summary      ✅
QCM          ✅
Mock Exam    ✅
```

Core Nova V1 architecture is operational.

---

# 35. Future Architecture

The current SQLite + Python retrieval system is appropriate for V1.

Future versions may introduce more advanced infrastructure if needed.

Possible future components include:

- PostgreSQL
- pgvector
- FastAPI
- LangGraph
- background workers
- more specialized local models
- optional cloud LLM providers

These should not be introduced unless they provide a clear architectural benefit.

---

# 36. Future Agents

Potential future agents include:

- Coding Agent
- Project Agent
- Research Agent
- Verification Agent
- Study Planner Agent
- Deadline Agent
- Communication Agent

These should share the same course-aware knowledge layer rather than becoming isolated systems.

---

# 37. Future University Integrations

Potential future integrations include:

- Microsoft Teams
- university email
- Moodle
- calendar
- cloud storage

Official APIs should be preferred over fragile scraping.

---

# 38. Core Development Principles

Nova should:

1. Ground academic answers in actual university material.
2. Keep courses isolated correctly.
3. Prefer professor and official course material for academic requirements.
4. Separate document ingestion from reasoning.
5. Use deterministic logic when it is more reliable or faster than an LLM.
6. Avoid unnecessary LLM calls.
7. Keep agents modular.
8. Keep one shared knowledge base.
9. Preserve traceability to source documents and pages.
10. Reject unsupported academic claims.
11. Keep private university data outside Git.
12. Record major architecture decisions.
13. Test important workflows through the real application.
14. Optimize for the actual local hardware environment.
15. Prioritize reliability and maintainability over unnecessary complexity.

---

# 39. V1 Architectural Summary

Nova V1 currently consists of:

```text
Structured Course Configuration
+
Local PDF Processing
+
Vision Fallback
+
Local Embeddings
+
SQLite Vector Store
+
Course-Aware Retrieval
+
Fast Orchestrator
+
Course Q&A
+
Homework Agent
+
Summary Agent
+
QCM Agent
+
Mock Exam Agent
+
Grounding and Verification
+
Streamlit Interface
```

This architecture provides a stable foundation for future Nova versions without requiring premature infrastructure complexity.