# Nova AI Setup Log

This file records the major setup steps completed while building Nova AI.

---

## 2026-09-18

### Repository Setup

- Created the Nova AI project.
- Created the local project directory.
- Created a private Git repository.
- Published the repository to GitHub.
- Selected the Python `.gitignore` template.

### Initial Project Structure

Created:

- `README.md`
- `CHANGELOG.md`
- `.env.example`
- `docs/`
- `src/`
- `tests/`
- `config/`
- `data/`

Temporary `.gitkeep` files were added to empty folders so Git could track them.

### Security

Established the rule that credentials and secrets must never be committed to GitHub.

Examples of protected information include:

- API keys
- Database passwords
- Microsoft client secrets
- Moodle tokens
- Access tokens
- `.env` files

An `.env.example` file was created only to document the environment variables Nova may require.

### Documentation

Created:

- `docs/architecture.md`
- `docs/source-policy.md`

The architecture document defines Nova's planned system structure.

The source policy defines which information sources Nova should prioritize for university-related tasks.

---

## Current Stage

Nova AI is currently in:

**Project Foundation / Pre-V1 Setup**

No application code has been written yet.

The current goal is to prepare:

- Repository structure
- Documentation
- Connected services
- Trusted university sources
- Development environment

before beginning Nova V1.

### Microsoft University Integration

Microsoft university account integration is currently postponed.

Reason:

- The university Microsoft account requires administrator permission before third-party connections can be authorized.

Affected integrations may include:

- Microsoft Teams
- Outlook Email
- Outlook Calendar
- SharePoint
- Microsoft Graph

Nova AI development will continue without these integrations.

Microsoft university integration should only be resumed when explicitly requested by the user.
### Source Preparation

- Added security rules preventing private university data from being committed to Git.
- Created the Nova AI source inventory.
- GitHub integration is operational.
- Microsoft university integrations are postponed pending administrator approval.
- Moodle integration remains planned for a later phase.

### Course Registry

Configured the initial active course registry for the 2026-2027 academic year.

Current courses:

- Data Structure and Algorithms
- Web Programming
- Analyse de projet
- NoSQL
- Architecture des ordinateurs
- AI
- Innovation Thinking
- Ethique et entreprise
- Natural Language Processing

Permanent internal course IDs were created in `config/courses.yaml`.

Private course folders were also created under `data/raw/courses/`.

The private course folders are excluded from Git tracking.

### Private Course Data Structure

Created the standardized local course structure for all active courses.

Each course now contains:

- lectures
- assignments
- labs
- projects
- past-exams
- professor-material
- personal-notes

The structure is documented in `docs/data-organization.md`.

Private academic files remain excluded from Git.

### Document Metadata System

Created the initial Nova AI document metadata system.

Added:

- `config/document-types.yaml`
- `config/document-metadata-template.yaml`
- `docs/metadata-schema.md`

Nova documents will eventually combine semantic retrieval with structured metadata such as:

- course
- document type
- source
- priority
- professor
- dates
- topic
- language
- version

### ChatGPT Project and GitHub Verification

The Nova AI ChatGPT Project was configured with the project instructions stored in:

`docs/chatgpt-project-instructions.md`

The project instructions were successfully tested.

Nova correctly identified:

- the project purpose
- all active courses
- the university source priority
- the current development phase
- the Microsoft university integration hold
- the rules for handling official course material

The GitHub connector was also tested from inside the Nova AI ChatGPT Project.

Nova successfully accessed the private repository:

`ElieAntoineGeagea/Nova-AI`

and retrieved live information from:

- `docs/`
- `config/courses.yaml`
- `config/document-types.yaml`
- `docs/architecture.md`

This confirms that the Nova AI ChatGPT Project can access and understand the live GitHub repository.

### Local ChatGPT Work Integration

Configured ChatGPT Desktop Work to access the local Nova AI workspace.

Local workspace:

`C:\Users\User\Nova AI\Nova-AI`

Nova successfully verified access to:

- project documentation
- configuration files
- source folders
- private local university data

The Web Programming pilot course was successfully detected with:

- 6 lecture files
- 2 assignment files
- 1 syllabus / professor-material file

The local university files remain excluded from GitHub through `.gitignore`.

ChatGPT Work can access these files locally when permission is granted, avoiding the need to manually upload every course document to the ChatGPT Project.

### Web Programming Pilot Metadata

Completed the first Nova AI course-ingestion metadata test using Web Programming.

Nova inspected 9 local course documents totaling 115 pages:

- 6 lectures
- 2 assignments
- 1 syllabus

Generated locally under:

`data/processed/web-programming/`

Files created:

- `source-inventory.yaml`
- `course-profile.yaml`

The metadata records:

- source identity
- course association
- document type
- titles and topics
- professor information where verified
- language
- source priority
- lecture / assignment numbers
- tags
- page counts
- current material scope
- planned syllabus topics not yet represented by teaching files
- assignment-specific submission requirements

No original course file was modified.

Processed academic metadata remains excluded from GitHub.

### Web Programming Course-Aware Retrieval Test

Completed the first source-grounded retrieval test using the local Web Programming course collection.

Nova successfully retrieved appropriate sources for:

- CSS selector combinators
- Assignment 2 submission requirements
- Flexbox vs CSS Grid
- current lecture coverage vs syllabus-planned JavaScript topics
- Assignment 1 vs Assignment 2 submission requirements

The test confirmed that Nova can:

- identify relevant course documents
- distinguish syllabus plans from currently available teaching material
- preserve assignment-specific instructions
- identify direct evidence versus inference
- avoid filling unsupported information with general knowledge
- cite the relevant local source files

One answer-generation issue was identified:

- the CSS combinator answer unnecessarily introduced a `-` symbol even though the requested combinators were space, `>`, `+`, and `~`

This reinforces the planned need for output verification in later Nova versions.

The local source-retrieval pilot is considered successful.

### Python Development Environment

Configured the initial Nova AI Python development environment.

Environment:

- Python 3.13.7
- Local virtual environment: `.venv`
- pip upgraded successfully

Created:

- `requirements.txt`

Initial Python dependencies:

- FastAPI
- Uvicorn
- Streamlit
- OpenAI
- LangGraph
- Pydantic
- python-dotenv
- PyYAML

The virtual environment is excluded from GitHub.

Python 3.13.7 successfully installed the initial Nova V1 dependencies without requiring a Python version change.  

### First Executable Nova Program

Created Nova AI's first Python program:

`src/main.py`

The program successfully:

- located the project root
- loaded `config/courses.yaml`
- parsed the YAML configuration
- filtered active courses
- displayed all 9 registered university courses

Execution command:

`python src/main.py`

The first executable Nova test completed successfully.

### Course Manager

Created the first reusable Nova AI application module:

`src/nova/course_manager.py`

The Course Manager can:

- load the course registry from `config/courses.yaml`
- return active courses
- find a course by:
  - permanent course ID
  - full course name
  - short name

Examples successfully tested:

- `NLP`
- `Web`
- `nosql`
- `AI`
- `analyse-de-projet`

`src/main.py` was updated to use the Course Manager instead of reading the YAML configuration directly.

### Document Manager

Created:

`src/nova/document_manager.py`

The Document Manager can:

- load document-type configuration from `config/document-types.yaml`
- locate a course's private local data folder
- recursively discover files belonging to a course

Tested successfully with Web Programming.

Nova found all 9 current local Web Programming source files:

- 6 lecture PDFs
- 2 assignment PDFs
- 1 syllabus

The Document Manager currently performs file discovery only.

It does not yet:
- parse document contents
- extract text
- generate metadata
- create embeddings
- perform semantic retrieval

### Metadata Manager

Created:

`src/nova/metadata_manager.py`

The Metadata Manager can:

- locate processed course metadata
- load `source-inventory.yaml`
- load `course-profile.yaml`
- return structured source records for a course
- safely return empty results when processed metadata is unavailable

Tested successfully with Web Programming.

Nova successfully connected:

- 9 raw local source files
- 9 metadata source records
- the Web Programming course profile

Verified profile values:

- Professor: Vasken Sarkis
- Language: English
- Total pages: 115
- Source count: 9
- Lectures: 6
- Assignments: 2
- Syllabus: 1

### Source Selector

Created:

`src/nova/source_selector.py`

The Source Selector can:

- retrieve all sources of a specific document type
- find assignments by assignment number
- find lectures by lecture number
- perform simple metadata keyword searches using:
  - title
  - topic
  - original filename
  - tags

Tested successfully with Web Programming.

Verified examples:

- Assignment 2 -> Responsive Landing Page
- Lecture 4 -> Layout with Flexbox
- Search `flexbox` returned:
  - Lecture 4
  - Lecture 5
  - Assignment 2

This retrieval is metadata-based only.

Semantic search and embeddings have not yet been added.

### Document Reader

Added PDF reading support using `pypdf`.

Created:

`src/nova/document_reader.py`

The Document Reader can:

- open PDF files
- count pages
- extract text when a PDF contains a text layer
- detect PDFs that require a fallback reading method
- return errors safely without crashing Nova

Tested with two Web Programming documents.

Assignment 2:
- 2 pages
- text extraction successful
- fallback not required

Lecture 4 - Layout with Flexbox:
- 18 pages
- PDF opened successfully
- no extractable text layer found
- fallback required

This confirms that Nova can distinguish text-based PDFs from image-based PDFs.

Image-based document processing has not yet been implemented.

### PDF Renderer

Added image-based PDF page rendering using PyMuPDF.

Created:

`src/nova/pdf_renderer.py`

The PDF Renderer can:

- open local PDF files
- render each page as a PNG image
- preserve page order using numbered filenames
- store rendered pages under `data/processed/`
- return page count and generated image paths
- fail safely when a file cannot be processed

Tested successfully with:

`04 - Layout with Flexbox.pdf`

The 18-page lecture was rendered into 18 PNG images.

Rendered images are stored locally under:

`data/processed/web-programming/rendered/lecture-04/`

Processed images remain excluded from GitHub.

No OpenAI API or external vision processing has been used yet.

### Local Vision Processing

Configured Nova AI to process image-based lecture slides locally using Ollama.

Local model:

`qwen2.5vl:3b`

Created:

`src/nova/vision_processor.py`

The Vision Processor can:

- send local slide images to Ollama
- use Qwen2.5-VL 3B for visual understanding
- extract grounded instructional content
- return structured JSON
- validate model output with Pydantic
- avoid cloud API usage for slide extraction

The initial strict schema-constrained generation was too slow on the current hardware.

The implementation was changed to:

Vision model
→ JSON output
→ Python JSON parsing
→ Pydantic validation

This lighter approach successfully processed:

`page_003.png`

from Lecture 4.

Verified extraction:

- Title: The Flexbox Model
- Body text: one-dimensional layout system
- Code: none
- Instructional visual: none

The local vision pipeline is operational.

### Automatic Document Processing

Created:

`src/nova/document_processor.py`

Nova can now automatically choose how to process a PDF.

Processing flow:

PDF

→ Try text extraction with `DocumentReader`

→ If text is available:
- preserve page numbers
- use extracted text directly

→ If no text layer is available:
- render PDF pages with `PDFRenderer`
- analyze rendered pages locally with `VisionProcessor`
- use Ollama with `qwen2.5vl:3b`

Tested successfully with:

Assignment 2:
- detected as text-based
- processed using text extraction

Lecture 4:
- detected as image-based
- processed using local vision
- successfully extracted slide content

The PDF renderer was also updated to use the current `pymupdf` import instead of the deprecated `fitz` API.

### Chunk Manager

Created:

`src/nova/chunk_manager.py`

The Chunk Manager can:

- process page-level document content
- create smaller retrieval chunks
- preserve document IDs
- preserve page numbers
- assign stable chunk IDs
- add overlap between chunks
- work with both:
  - normal PDF text extraction
  - vision-extracted lecture slides

Tested successfully with:

- Assignment 2
- Lecture 4 page 3

This completes the first document-to-chunk pipeline needed for Nova AI RAG.

### Local Embedding Layer

Created:

`src/nova/embedding_manager.py`

Configured Nova AI to generate semantic embeddings locally using Ollama and:

`embeddinggemma`

The Embedding Manager can:

- embed individual text strings
- embed document chunks
- preserve chunk metadata
- report embedding errors
- run locally without a cloud API key

Tested successfully with a Flexbox sentence.

Result:

- Success: true
- Embedding dimensions: 768
- Error: none

Nova AI can now convert course content into semantic vectors for retrieval.

### Semantic Retrieval

Created:

`src/nova/retrieval_manager.py`

Nova AI can now perform semantic search using locally generated embeddings.

The Retrieval Manager:

- embeds the user's query with EmbeddingGemma
- compares the query vector with document chunk vectors
- calculates cosine similarity
- ranks chunks by semantic relevance
- returns the most relevant results

Initial retrieval test:

Query:

`How does Flexbox arrange elements?`

Results:

1. Flexbox chunk — similarity 0.6546
2. CSS Grid chunk — similarity 0.4579
3. HTML Forms chunk — similarity 0.2847

The correct Flexbox chunk was ranked first.

This confirms Nova AI's first working semantic retrieval pipeline.

### Persistent Vector Storage

Created:

`src/nova/vector_store.py`

Nova AI can now persist document chunks and embeddings locally using SQLite.

The Vector Store stores:

- chunk ID
- document ID
- page number
- chunk index
- chunk text
- embedding vector

Tested successfully with two Web Programming chunks.

Results:

- 2 chunks saved
- 0 failures
- 2 chunks loaded from the database
- each embedding preserved 768 dimensions

Database location:

`data/processed/nova_vectors.db`

The database remains local because `data/processed/` is ignored by Git.

Nova AI can now preserve embeddings between program runs instead of regenerating them every time.

### Persistent Semantic Retrieval

Updated:

`src/nova/retrieval_manager.py`

Added support for semantic retrieval directly from the local SQLite vector store.

Nova AI can now:

- load previously stored document chunks
- reuse previously generated embeddings
- embed only the new user query
- compare the query against stored vectors
- rank stored course content by semantic similarity

Test query:

`How does Flexbox arrange elements?`

Results:

1. Flexbox chunk — similarity 0.6546
2. CSS Grid chunk — similarity 0.4579

The correct Flexbox chunk was ranked first.

This confirms that Nova can perform semantic retrieval across program runs without regenerating document embeddings.

### End-to-End Document Ingestion

Created:

`src/nova/ingestion_manager.py`

The Ingestion Manager connects Nova AI's document pipeline into one automatic workflow:

PDF
→ Document Processor
→ Chunk Manager
→ Embedding Manager
→ Vector Store

Tested successfully with the real Web Programming Assignment 2 PDF.

Results:

- Processing method: text
- Chunks created: 3
- Chunks embedded: 3
- Chunks saved: 3
- Embedding failures: 0
- Stored embedding dimensions: 768

Nova AI can now ingest a real university PDF and persist its semantic representations locally in SQLite.

### Real Course Document Retrieval

Tested semantic retrieval against the actual ingested Web Programming Assignment 2 document.

Query:

`What do I need to submit for Assignment 2?`

Nova retrieved three relevant chunks from the real assignment.

The exact submission instructions were found in the second-ranked chunk:

- submit a GitHub repository link
- submit a zipped project folder
- include at least two screenshots
- screenshots must show mobile and desktop widths

The first-ranked chunk contained general assignment requirements rather than the exact submission instructions.

This confirms that real-document retrieval works, while also showing that retrieval ranking can be improved later with reranking or more advanced chunking.

### Grounded Answer Generation

Created:

`src/nova/answer_generator.py`

Nova AI can now generate answers from retrieved course material using the local Qwen model.

The Answer Generator:

- receives semantically retrieved chunks
- answers using only the provided course material
- avoids unsupported outside information
- returns structured JSON
- requires a source for every factual claim
- validates source labels in Python
- programmatically adds citations to the final answer
- supports an insufficient-context response when the retrieved material does not contain an answer

Test question:

`What do I need to submit for Assignment 2?`

Nova correctly answered:

- submit a GitHub repository link and a zipped project folder
- include at least two screenshots showing mobile and desktop widths

Both requirements were correctly cited to Source 2.

This confirms the first complete grounded RAG question-answering pipeline for Nova AI.

### Course-Aware RAG

Updated Nova AI's RAG pipeline to preserve and filter by course.

Updated:

- `src/nova/chunk_manager.py`
- `src/nova/vector_store.py`
- `src/nova/ingestion_manager.py`
- `src/nova/retrieval_manager.py`

Each chunk can now store an explicit:

`course_id`

Example:

`web-programming`

The SQLite vector store was upgraded to preserve course IDs while remaining compatible with older databases.

Nova can now:

- ingest documents with a course ID
- store the course ID with every chunk
- retrieve chunks from one specific course
- avoid mixing unrelated courses during semantic search
- return a clear error if a selected course has no indexed material

Tested successfully with Web Programming Assignment 2.

Results:

- 3 chunks ingested
- all 3 stored as `web-programming`
- Web Programming retrieval succeeded
- NLP retrieval correctly returned no matching chunks

This establishes the first course-aware RAG pipeline for Nova AI.

### Automatic Course Routing

Created:

`src/nova/course_router.py`

Nova AI can now determine which university course a student's question belongs to.

The Course Router uses two routing methods:

1. Deterministic course-name detection
   - detects explicit course names and short names
   - uses whole-word matching to avoid substring errors

2. Local LLM classification
   - uses Qwen when the course is not explicitly mentioned
   - returns a course ID, confidence score, and reason
   - can return no course when the question is ambiguous

Tested successfully with:

- Web Programming assignment question
  → `web-programming`

- Linked list question
  → `data-structures-and-algorithms`

- Ambiguous study request
  → no course selected

A substring-matching bug where `AI` was incorrectly detected inside the word `explain` was identified and fixed using regex whole-word matching.

### Unified Nova RAG Service

Created:

`src/nova/rag_service.py`

The RAG Service combines Nova AI's core question-answering components into one workflow:

Question
→ Course Router
→ Course-aware semantic retrieval
→ Grounded answer generation
→ Validated citations

The service can automatically determine the relevant university course or accept an explicit course ID when the course is already known.

Tested with:

`What do I need to submit for Assignment 2 in Web Programming?`

Results:

- course automatically detected as `web-programming`
- routing confidence: 1.0
- semantic retrieval succeeded
- grounded answer generated successfully
- submission requirements were complete
- factual claims included validated source citations

Nova AI now has a complete course-aware RAG question-answering service accessible through a single `ask()` call.

### Nova Orchestrator

Created:

`src/nova/orchestrator.py`

The Nova Orchestrator provides the first agent-routing layer for Nova AI.

It can classify student requests into:

- `course_qa`
- `homework`
- `summary`
- `qcm`
- `mock_exam`

The `course_qa` intent is already connected to the Nova RAG Service.

The remaining intents are recognized and will be connected to specialist agents.

Intent routing was tested successfully with:

- Flexbox explanation → `course_qa`
- Assignment help → `homework`
- Lecture summary → `summary`
- QCM generation → `qcm`
- Mock exam generation → `mock_exam`

All five test requests were classified correctly.

### Homework Agent

Created:

`src/nova/homework_agent.py`

The Homework Agent provides step-by-step help for university assignments using course-aware retrieval.

The agent can:

- automatically determine the relevant course
- retrieve relevant assignment material
- explain the assignment goal
- break the work into manageable steps
- preserve explicit assignment requirements
- preserve submission requirements
- distinguish course requirements from workflow suggestions
- verify supporting evidence against retrieved source text
- attach citations programmatically instead of trusting the LLM to choose source labels

Initial citation testing revealed that the language model could select an incorrect source label even when the generated homework guidance was correct.

The citation system was therefore redesigned:

LLM-generated evidence
→ Python searches actual retrieved source text
→ matching source is identified
→ citation is attached programmatically

Tested successfully with Web Programming Assignment 2.

The Homework Agent correctly identified requirements including:

- multi-section landing page
- CSS Grid for overall layout
- Flexbox within sections
- mobile-first design
- media query
- design-system requirements
- responsive layout constraints
- GitHub repository submission
- zipped project folder
- mobile and desktop screenshots

Submission requirements were correctly mapped to the source chunk containing the Submission Guidelines.

### Homework Agent Orchestration

Connected the Homework Agent to the Nova Orchestrator.

The Orchestrator can now automatically execute two complete workflows:

- `course_qa`
  → Nova RAG Service

- `homework`
  → Homework Agent

Tested with:

`Help me solve Assignment 2 in Web Programming.`

Results:

- intent detected as `homework`
- course detected as `web-programming`
- Homework Agent executed automatically
- assignment requirements were retrieved successfully
- a structured step-by-step plan was generated
- submission requirements were preserved
- citations remained grounded in the correct retrieved source chunks

Nova AI can now route a natural student request directly to the correct working specialist system without manually invoking the Homework Agent.

### Summarizer Agent

Created:

`src/nova/summarizer_agent.py`

The Summarizer Agent can summarize an indexed university document using course-aware document retrieval.

The agent can:

- automatically determine the relevant course
- identify a requested lecture or assignment
- load all indexed chunks belonging to the target document
- preserve document order using page and chunk numbers
- summarize the document broadly rather than retrieving only a few relevant chunks
- generate evidence-backed summary points
- map evidence back to actual source chunks
- attach citations programmatically
- detect source chunks that were not covered in the initial summary
- perform a targeted second pass to include important missing sections

Tested successfully with Web Programming Assignment 2.

The initial implementation summarized the assignment requirements but omitted the grading rubric.

A coverage-checking stage was therefore added:

Initial summary
→ identify unused source chunks
→ summarize important missing content
→ append verified points

The improved summary covered:

- assignment purpose
- CSS Grid requirements
- Flexbox requirements
- mobile-first responsive design
- media queries
- design-system requirements
- layout constraints
- technical CSS requirements
- submission instructions
- grading rubric criteria

One generated point could not be confidently matched to exact source evidence and was explicitly marked as unverified instead of receiving a potentially incorrect citation.

### Summarizer Agent Orchestration

Connected the Summarizer Agent to the Nova Orchestrator.

The Orchestrator can now automatically execute three complete workflows:

- `course_qa`
  → Nova RAG Service

- `homework`
  → Homework Agent

- `summary`
  → Summarizer Agent

Tested with:

`Summarize Assignment 2 in Web Programming.`

Results:

- intent detected as `summary`
- course detected as `web-programming`
- target document detected as `web-assignment-02`
- Summarizer Agent executed automatically
- full-document summary generated
- assignment requirements were preserved
- technical requirements were included
- submission requirements were included
- grading rubric information from page 2 was included
- citations remained grounded in the indexed source chunks

Nova AI can now route natural summary requests directly to the Summarizer Agent without manual invocation.

### QCM Agent

Created:

`src/nova/qcm_agent.py`

The QCM Agent generates multiple-choice practice questions using indexed university material.

Several generation strategies were tested.

Earlier approaches allowed the language model to generate the question-answer relationship directly. This produced plausible but unsupported questions, including cases where a concept appeared in the evidence but did not actually answer the question.

The final V1 design uses deterministic grounding:

Indexed course chunks
→ Python extracts exact source statements
→ Qwen selects a meaningful answer phrase contained in the statement
→ Python verifies that the answer exists in the statement
→ Python removes the answer phrase to create the question
→ distractors are added
→ the correct option is assigned programmatically

This prevents the model from inventing the factual relationship between the question and answer.

The QCM Agent also:

- automatically determines the course
- detects the requested number of questions
- defaults to 10 questions when no number is specified
- limits generation to 30 questions per request
- preserves source citations
- rejects facts that cannot be grounded in the indexed course material

Tested successfully with:

`Make me 5 QCM questions about Assignment 2 in Web Programming.`

Results:

- course: `web-programming`
- 5 requested questions
- 5 generated questions
- all questions grounded in actual Assignment 2 source statements
- no unverified questions
- no invented requirements

The V1 Q

### QCM Agent Orchestration

Connected the QCM Agent to the Nova Orchestrator.

The Orchestrator can now automatically execute four complete workflows:

- `course_qa`
  → Nova RAG Service

- `homework`
  → Homework Agent

- `summary`
  → Summarizer Agent

- `qcm`
  → QCM Agent

Tested with:

`Make me 5 QCM questions about Assignment 2 in Web Programming.`

Results:

- intent detected as `qcm`
- course detected as `web-programming`
- QCM Agent executed automatically
- 5 questions requested
- 5 grounded questions generated
- every question was built from an exact statement in the indexed course material
- correct answers were verified against the source statement
- citations were preserved
- no unsupported or unverified questions were included

Nova AI can now route natural quiz-generation requests directly to the QCM Agent.CM format currently favors grounded fill-in-the-blank multiple-choice questions. Greater question-style diversity can be added later while preserving the same grounding guarantees.

### Mock Exam Agent

Created:

`src/nova/mock_exam_agent.py`

The Mock Exam Agent creates structured practice exams using only indexed university material.

The V1 mock exam contains:

- 5 Multiple Choice questions
- 4 Short Answer questions
- 3 Applied Questions

Several implementations were tested.

An early version allowed the language model to generate complete exam questions directly. This caused:

- unsupported technical concepts
- duplicate questions
- unverified answers
- outside information not present in the indexed material

The final V1 architecture uses deterministic grounding.

Multiple Choice:
- generated through the grounded QCM Agent
- based on exact indexed statements
- correct answers validated against source material

Short Answer:
- generated from exact indexed course statements
- model answers preserve the original source statement
- source citations are attached directly

Applied Questions:
- generated from explicit indexed course requirements
- questions ask how a solution would satisfy the requirement
- model answers preserve the exact requirement
- citations remain tied to the original source

The agent also allocates source material across sections to reduce duplication.

Tested successfully with:

`Create a mock exam for Web Programming.`

Results:

- course: `web-programming`
- 5 grounded Multiple Choice questions
- 4 grounded Short Answer questions
- 3 grounded Applied Questions
- 12 total questions
- no unverified answers
- no unsupported outside facts
- all three exam sections populated successfully

### Complete Nova V1 Orchestrator

Connected the Mock Exam Agent to the Nova Orchestrator.

Nova AI now supports five complete routed workflows:

- `course_qa`
  → Nova RAG Service

- `homework`
  → Homework Agent

- `summary`
  → Summarizer Agent

- `qcm`
  → QCM Agent

- `mock_exam`
  → Mock Exam Agent

Final orchestration test:

`Create a mock exam for Web Programming.`

Results:

- intent detected as `mock_exam`
- confidence: 1.0
- course detected as `web-programming`
- Mock Exam Agent executed automatically
- 5 grounded Multiple Choice questions generated
- 4 grounded Short Answer questions generated
- 3 grounded Applied Questions generated
- 12 total questions
- no unverified answers
- no unsupported outside facts
- source citations preserved

This completes the first full Nova AI V1 agent-routing architecture.

A natural student request can now enter through a single Nova Orchestrator and automatically reach the appropriate specialist system.

### Permanent Nova V1 Database

Created:

`src/nova/app_config.py`

Nova AI now has a centralized application configuration for important project paths.

The permanent V1 database is:

`data/processed/nova.db`

This replaces temporary development databases such as:

- `nova_course_test.db`
- `nova_ingestion_test.db`

The permanent database was initialized successfully through the existing `VectorStore`.

Initial status:

- database created successfully
- chunk table initialized
- course-aware schema available
- 0 chunks stored before production ingestion

The `data/processed` directory remains excluded from Git, so the local database and indexed university material are not pushed to GitHub.

From this milestone onward, Nova V1 will use `nova.db` as its main local knowledge database.

### Production Course Ingestion

Created:

`src/nova/production_ingestion.py`

Nova AI now has a production ingestion service that can automatically scan the real university course folders and prepare documents for ingestion into the permanent Nova database.

The ingestion workflow can:

- scan all active course folders under `data/raw/courses`
- recursively discover PDF course material
- determine the course ID
- identify document types
- generate stable document IDs
- create dedicated rendered-page directories
- pass documents through the existing ingestion pipeline
- store processed chunks in the permanent vector database
- perform a dry run before processing documents

Stable document IDs follow patterns such as:

- `web-programming-lecture-04`
- `web-programming-assignment-02`
- `web-programming-syllabus`

A production dry run was completed successfully.

Results:

- 9 PDFs discovered
- 6 lectures
- 2 assignments
- 1 syllabus
- all documents assigned to `web-programming`
- stable document IDs generated successfully
- no documents processed during the dry run
- permanent `nova.db` remained at 0 chunks

The production ingestion discovery layer is ready for real indexing.

### First Production Documents Indexed

Performed the first real ingestion into Nova AI's permanent database:

`data/processed/nova.db`

The initial production ingestion intentionally focused on the three text-based Web Programming documents before processing the image-based lecture PDFs.

Documents indexed:

- `web-programming-assignment-01`
- `web-programming-assignment-02`
- `web-programming-syllabus`

Results:

- 3 documents selected
- 3 documents successfully processed
- 0 documents failed
- Assignment 1 produced 3 chunks
- Assignment 2 produced 3 chunks
- Syllabus produced 9 chunks
- 15 total chunks stored in `nova.db`

All three documents were processed using the text extraction pipeline.

The permanent Nova knowledge database now contains its first real university course material.

The six image-based Web Programming lecture PDFs remain to be processed through the local PDF rendering and Ollama vision pipeline.


### Explicit Document Targeting

Production testing of `nova.db` revealed a retrieval issue.

A question explicitly asking about Web Programming Assignment 2 could retrieve semantically similar chunks from:

- Assignment 1
- Assignment 2
- the syllabus

This caused an answer about Assignment 2 to incorrectly include submission instructions from Assignment 1.

The Nova RAG Service was updated with explicit document targeting.

When a query explicitly references:

- `Assignment N`
- `Lecture N`
- `Syllabus`

Nova now detects the requested document before semantic retrieval and limits the answer context to chunks belonging to that document.

Example:

`What are the submission requirements for Assignment 2 in Web Programming?`

Now resolves to:

`web-programming-assignment-02`

Production test results:

- permanent database: `nova.db`
- 15 production chunks available
- course detected as `web-programming`
- only Assignment 2 chunks were supplied to answer generation
- Assignment 1 contamination was eliminated
- correct submission requirements were returned:
  - GitHub repository link
  - zipped project folder
  - at least two screenshots showing mobile and desktop widths

Explicit document targeting is now active in the production RAG workflow.

### First Production Vision Lecture Indexed

Performed the first production ingestion of an image-based lecture PDF into the permanent Nova database.

Document:

`web-programming-lecture-04`

Source:

`04 - Layout with Flexbox.pdf`

Pipeline:

PDF
→ page rendering
→ local Qwen2.5-VL vision processing
→ structured slide extraction
→ chunking
→ local embeddings
→ permanent vector database

Results:

- processing method: `vision`
- source PDF: 18 pages
- 15 chunks created
- 15 chunks embedded
- 15 chunks saved
- 0 embedding failures
- no ingestion errors
- `nova.db` increased from 15 to 30 chunks

This confirms that Nova's production ingestion pipeline works end-to-end for both text-based PDFs and image-based lecture PDFs without requiring a cloud AI API.

### Duplicate Production Ingestion Protection

Nova AI production ingestion now checks whether a document is already present in the permanent vector database before processing it.

Added document-level VectorStore capabilities:

- `get_chunks_by_document()`
- `count_chunks_by_document()`
- `document_exists()`

The production ingestion pipeline now:

1. discovers a university document
2. checks its stable `document_id`
3. checks whether chunks already exist in `nova.db`
4. skips the document immediately if it is already indexed

A `force=True` option remains available for intentional re-ingestion in the future.

Tested with:

`web-programming-lecture-04`

Results:

- document already indexed: true
- existing chunks: 15
- ingestion skipped successfully
- 0 new chunks saved
- database remained at 30 chunks
- no vision-model processing was repeated

This prevents unnecessary local vision processing and duplicate production ingestion.

### Vision Ingestion Progress Reporting

Improved the image-based PDF processing workflow so long local vision ingestion jobs provide visible progress.

The Document Processor now reports:

- when a text layer is unavailable
- when PDF rendering begins
- total number of pages to process
- current page number
- successful page completion
- page-level processing errors
- completion of the full vision stage

Example progress:

`Processing page 1/18...`

`Page 1 completed.`

This prevents long local Ollama vision processing jobs from appearing frozen.

The progress system was tested on one page of:

`04 - Layout with Flexbox.pdf`

Results:

- vision fallback detected correctly
- PDF page count: 18
- 1 page processed for the test
- page progress displayed correctly
- vision processing completed successfully
- no production database changes were made during the test

### Full Web Programming Production Ingestion

Completed production indexing of the remaining Web Programming lecture material.

Documents processed:

- `web-programming-lecture-01`
- `web-programming-lecture-02`
- `web-programming-lecture-03`
- `web-programming-lecture-05`
- `web-programming-lecture-06`

Lecture 4 had already been indexed previously.

Results:

- 5 lectures completed
- 0 lectures skipped
- 0 lectures failed
- 81 new chunks saved
- permanent `nova.db` increased to 111 total chunks

Web Programming is now fully represented in the production database with:

- 6 lectures
- 2 assignments
- 1 syllabus

The image-based lecture PDFs were processed locally through:

PDF rendering
→ Qwen2.5-VL vision extraction
→ structured page content
→ chunking
→ local embeddings
→ permanent vector storage

No cloud AI API was required.

The Web Programming course is now ready for production RAG, homework assistance, summaries, QCM generation, and mock exams using the permanent Nova database.

### End-to-End Production Lecture RAG Test

Completed an end-to-end production test using the fully indexed Web Programming course in the permanent Nova database.

Test query:

`What is Flexbox according to Lecture 4 in Web Programming?`

Production state:

- database: `data/processed/nova.db`
- total indexed chunks: 111
- course: `web-programming`
- explicit document target: `web-programming-lecture-04`

Results:

- Orchestrator executed successfully
- intent detected as `course_qa`
- course detected as `web-programming`
- Lecture 4 targeting worked correctly
- only Lecture 4 chunks were supplied as evidence
- no assignments, syllabus, or other lectures contaminated retrieval
- grounded answer generated successfully
- source citations preserved

The successful test confirms the complete production path:

User request
→ Nova Orchestrator
→ Course Router
→ explicit document targeting
→ permanent `nova.db`
→ vision-extracted lecture knowledge
→ grounded answer with citations

Nova AI can now answer questions from real image-based university lecture material through the production RAG stack.

### First Nova AI Streamlit Interface

Created:

`src/app.py`

Nova AI now has its first interactive Streamlit application.

The interface includes:

- conversational chat input
- persistent session conversation history
- automatic course detection
- optional manual course selection
- access to the permanent `nova.db`
- indexed chunk count
- course Q&A
- homework assistance
- summaries
- QCM generation
- mock exam generation
- expandable source citations
- conversation reset

The first production UI test used:

`What is Flexbox according to Lecture 4 in Web Programming?`

Results:

- Streamlit launched successfully
- permanent production database loaded
- 111 indexed chunks available
- intent detected as `course_qa`
- Web Programming detected correctly
- Lecture 4 targeted correctly
- grounded Flexbox answer generated
- source citations displayed successfully

This confirms the complete Nova V1 application path:

Browser
→ Streamlit UI
→ Nova Orchestrator
→ course routing
→ production RAG
→ permanent nova.db
→ grounded response
→ displayed sources

### Fast Intent Routing

Optimized Nova AI request routing to reduce unnecessary local LLM calls.

Previously, every request was sent to Qwen2.5-VL to classify its intent before the appropriate Nova agent could run.

The Orchestrator now performs deterministic Python-based routing first.

Fast routing currently detects:

- normal course questions
- homework requests
- summaries
- QCM / MCQ / quiz requests
- mock exam requests

The local LLM is now used for intent classification only when a request is ambiguous and cannot be classified confidently with deterministic rules.

For explicit course names, the existing Course Router also performs Python-based course detection without invoking the LLM.

Example production request:

`What is Flexbox according to Lecture 4 in Web Programming?`

Optimized path:

User request
→ Python intent detection
→ Python course detection
→ Python Lecture 4 targeting
→ permanent vector database
→ grounded answer generation

The same Streamlit query was tested before and after the optimization and became noticeably faster.

This reduces unnecessary local CPU inference while preserving an LLM fallback for ambiguous requests.

### Targeted Semantic Document Retrieval

Optimized Nova AI's explicit document retrieval workflow.

Previously, when a question explicitly referenced a document such as:

`Lecture 4`

Nova correctly restricted retrieval to that document, but then sent every indexed chunk from the document to the answer model.

For Web Programming Lecture 4 this meant:

- 15 available lecture chunks
- all 15 chunks sent to Qwen
- 15 sources displayed in the UI

The RAG Service now performs semantic ranking inside the explicitly targeted document.

Updated workflow:

Explicit document detection
→ restrict to the requested document
→ semantic similarity ranking within that document
→ select the 5 most relevant chunks
→ grounded answer generation

Tested with:

`What is Flexbox according to Lecture 4 in Web Programming?`

Results:

- course: `web-programming`
- target document: `web-programming-lecture-04`
- 15 Lecture 4 chunks available
- 5 most relevant chunks selected
- answer remained grounded in Lecture 4
- Streamlit source panel reduced from 15 sources to 5
- response latency improved

This preserves strict document isolation while reducing unnecessary LLM context and improving Nova's response speed.

### Explicit Homework Assignment Targeting

Improved Nova AI's Homework Agent so explicit assignment requests are isolated to the requested assignment document.

Previously, a request such as:

`Help me solve Assignment 2 in Web Programming.`

performed semantic retrieval across the entire Web Programming course.

This could retrieve unrelated course chunks and omit important assignment requirements, especially submission instructions.

The Homework Agent now:

- detects explicit assignment references such as `Assignment 2`
- maps them to the corresponding indexed assignment document
- loads all chunks from that assignment
- excludes unrelated assignments and lectures
- preserves all technical and submission requirements
- continues to verify requirement evidence against retrieved source text

Production UI test:

`Help me solve Assignment 2 in Web Programming.`

Results:

- intent: `homework`
- course: `web-programming`
- Assignment 2 targeted correctly
- 3 Assignment 2 chunks loaded
- CSS Grid requirement preserved
- Flexbox requirement preserved
- mobile-first requirement preserved
- media query requirement preserved
- design-system requirement preserved
- 320px–1440px layout requirement preserved
- GitHub repository link requirement preserved
- zipped project folder requirement preserved
- mobile and desktop screenshot requirement preserved

The Homework Agent now keeps explicit assignment requests isolated and complete.

### Production Summary Agent Validation

Optimized and validated Nova AI's lecture summarization workflow.

The Summary Agent now:

- targets the explicitly requested lecture or assignment
- loads the complete indexed document
- performs a single local LLM summarization pass
- verifies every generated study point against indexed source text
- removes near-duplicate points using deterministic Python logic
- excludes unsupported claims
- preserves important concepts from across the document
- displays grounded source citations

The previous two-pass summarization approach was removed because it caused excessive latency on the local CPU environment.

Production test:

`Summarize Lecture 4 in Web Programming.`

Results:

- intent: `summary`
- course: `web-programming`
- Lecture 4 targeted correctly
- all 15 Lecture 4 chunks available
- 8 distinct verified study points generated
- no unverified claims
- no significant repetition
- foundational Flexbox concepts preserved
- practical layout patterns preserved
- source citations displayed successfully

The one-pass architecture provides a better balance between completeness, grounding, and local response time.

### Production QCM Agent Validation

Optimized and validated Nova AI's grounded QCM generation workflow.

The QCM Agent now:

- detects explicit lecture, assignment, and syllabus references
- isolates retrieval to the requested document
- selects a small representative set of chunks
- uses Python to extract and rank candidate source statements
- sends only a small candidate set to the local LLM
- performs one lightweight LLM generation call
- resolves answers back to exact source wording
- validates questions and answers deterministically in Python
- rejects unsupported generated facts
- produces four-option multiple-choice questions with citations

Production test:

`Make me 5 QCM questions about Lecture 4 in Web Programming.`

Results:

- intent: `qcm`
- course: `web-programming`
- Lecture 4 targeted correctly
- 6 representative Lecture 4 chunks used
- 5 QCM questions generated successfully
- questions focused on Flexbox course content
- unrelated Web Programming material excluded
- all accepted answers passed grounding verification
- source citations displayed successfully

The optimized pipeline significantly reduces the amount of context sent to the local model while preserving strict grounding.

### Production Mock Exam Agent Validation

Validated and improved Nova AI's complete mock exam workflow.

The Mock Exam Agent generates a 12-question grounded practice exam containing:

- 5 Multiple Choice questions
- 4 Short Answer questions
- 3 Applied questions

Improvements made during production validation:

- introduced one consistent source registry for the entire exam
- mapped QCM citations to the correct underlying indexed chunks
- removed the previous source-label collision between the QCM Agent and Mock Exam Agent
- reduced the displayed source list from all course chunks to only sources actually used
- improved Short Answer and Applied question diversity
- prefers material from different indexed documents when possible
- prevents repeated use of identical evidence across exam sections

Production test:

`Create a mock exam for Web Programming.`

Results:

- intent: `mock_exam`
- course: `web-programming`
- 12 total questions generated successfully
- 5 grounded MCQs
- 4 grounded Short Answer questions
- 3 grounded Applied questions
- questions remained inside Web Programming material
- source labels remained consistent throughout the exam
- source panel reduced from 111 chunks to 8 actually cited chunks
- improved coverage across different Web Programming topics and documents

This completes production validation of all five Nova V1 workflows.

---

## 2026-09-30

### Nova AI V1 Completion

Completed the first production-ready Nova AI V1 milestone.

Nova V1 now includes:

- multi-course configuration
- private university data organization
- PDF text extraction
- image-only PDF processing through local vision
- local embeddings
- persistent SQLite knowledge storage
- duplicate-ingestion protection
- course-aware semantic retrieval
- explicit lecture, assignment, and syllabus targeting
- deterministic intent routing
- deterministic course routing
- Nova Orchestrator
- Course Q&A workflow
- Homework Agent
- Summary Agent
- QCM Agent
- Mock Exam Agent
- grounded source citations
- Streamlit user interface

### Production Knowledge Base

The first fully indexed production course is:

`Web Programming`

Indexed material:

- 6 lectures
- 2 assignments
- 1 syllabus
- 9 total documents
- 115 PDF pages
- 111 stored chunks

The production knowledge base is stored locally in:

`data/processed/nova.db`

Private academic material and the database remain excluded from GitHub.

### Production Workflow Validation

All five core Nova workflows were tested successfully through the Streamlit interface.

#### Course Q&A

Test:

`What is Flexbox according to Lecture 4 in Web Programming?`

Validated:

- correct intent routing
- correct course detection
- Lecture 4 isolation
- targeted semantic retrieval
- grounded response
- source citations

#### Homework Agent

Test:

`Help me solve Assignment 2 in Web Programming.`

Validated:

- Assignment 2 isolation
- complete assignment retrieval
- technical requirements preserved
- submission requirements preserved
- unrelated course material excluded

#### Summary Agent

Test:

`Summarize Lecture 4 in Web Programming.`

Validated:

- full requested document coverage
- one-pass local summarization
- grounded study points
- duplicate filtering
- unsupported claim rejection
- source citations

#### QCM Agent

Test:

`Make me 5 QCM questions about Lecture 4 in Web Programming.`

Validated:

- Lecture 4 targeting
- representative source selection
- 5 grounded QCM questions
- exact-answer verification
- unsupported question rejection
- source citations

#### Mock Exam Agent

Test:

`Create a mock exam for Web Programming.`

Validated:

- 5 Multiple Choice questions
- 4 Short Answer questions
- 3 Applied questions
- 12 total questions
- consistent source registry
- improved document diversity
- grounded model answers
- only cited chunks displayed in the source panel

### Performance Improvements

Nova V1 was optimized for local CPU inference.

Implemented optimizations include:

- deterministic intent routing before LLM fallback
- deterministic explicit-course detection
- targeted retrieval inside explicit documents
- one-pass summarization
- reduced QCM model context
- duplicate-ingestion protection
- smaller source panels
- Streamlit backend resource caching

### Documentation Cleanup

Updated project documentation to match the actual V1 implementation.

Updated:

- `README.md`
- `docs/roadmap.md`
- `docs/architecture.md`
- `docs/decisions.md`

Documentation now reflects:

- SQLite instead of PostgreSQL for V1
- local Ollama inference
- the permanent `nova.db`
- all five completed workflows
- Mock Exam as a V1 capability
- deterministic routing
- current production ingestion architecture
- actual V1 status

### Development Entry Point Cleanup

Updated:

`src/main.py`

The previous hard-coded Flexbox production test was removed.

`python src/main.py`

now acts as a simple backend health check showing:

- production database path
- indexed chunk count
- active courses
- successful backend loading
- Streamlit launch command

The actual Nova application remains:

`src/app.py`

Launch command:

`streamlit run src/app.py`

### Final V1 Validation Checks

Completed:

- backend health check
- production database check
- active-course configuration check
- `git diff --check`
- full Python syntax compilation with `compileall`
- Python dependency consistency check with `pip check`

No blocking issues were found.

### V1 Status

**Nova AI V1 complete.**