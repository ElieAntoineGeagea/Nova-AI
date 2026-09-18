# Nova AI Data Organization

This document defines how Nova AI organizes private university data locally.

The actual university files are not committed to GitHub.

---

## 1. Private Data Location

Private academic data is stored under:

`data/`

The main structure is:

data/

- raw/
- processed/
- uploads/
- private/

These folders are excluded from Git tracking through `.gitignore`.

---

## 2. Raw Data

Original university material is stored under:

`data/raw/`

Structure:

data/raw/

- courses/
- university/
- past-exams/

---

## 3. Course Structure

Each active course has its own folder under:

`data/raw/courses/`

Example:

data/raw/courses/web-programming/

Each course uses the following standard structure:

- lectures/
- assignments/
- labs/
- projects/
- past-exams/
- professor-material/
- personal-notes/

---

## 4. Folder Purpose

### lectures/

Contains:

- lecture PDFs
- PowerPoints
- slides
- official lecture notes

### assignments/

Contains:

- homework instructions
- assignment briefs
- grading instructions
- submitted assignment references where appropriate

### labs/

Contains:

- lab sheets
- practical exercises
- coding sessions
- guided exercises

### projects/

Contains:

- project briefs
- requirements
- project files
- rubrics
- supporting documents

### past-exams/

Contains:

- previous exams
- quizzes
- QCMs / MCQs
- previous corrections

### professor-material/

Contains:

- supplementary professor documents
- clarifications
- examples
- extra reading
- professor-provided reference material

### personal-notes/

Contains:

- personal notes
- summaries
- revision sheets
- study notes

---

## 5. Active Courses

Current course folders:

- data-structures-and-algorithms
- web-programming
- analyse-de-projet
- nosql
- architecture-des-ordinateurs
- ai
- innovation-thinking
- ethique-et-entreprise
- nlp

The canonical course definitions are stored in:

`config/courses.yaml`

---

## 6. Upload Inbox

New unclassified files may first be placed in:

`data/uploads/inbox/`

Future Nova workflows may automatically:

1. detect a new file
2. identify the course
3. identify the document type
4. move or copy it to the correct location
5. extract the content
6. attach metadata
7. process it for retrieval

---

## 7. Processed Data

`data/processed/`

will eventually contain machine-processed versions of academic material.

Examples:

- extracted text
- cleaned text
- document chunks
- generated metadata
- embedding-related data
- ingestion records

Original source files should remain available separately.

---

## 8. Private Data

`data/private/`

is reserved for especially sensitive information.

Examples may include:

- grades
- private university records
- personal academic information
- temporary credentials or exports

Credentials themselves should still be stored using secure environment variables or appropriate secret storage rather than plain files whenever possible.

---

## 9. GitHub Rule

GitHub stores:

- code
- documentation
- configuration templates
- architecture
- tests

GitHub does NOT store:

- lecture files
- assignment PDFs
- personal academic data
- grades
- Moodle downloads
- private university documents
- secrets

---

## 10. Design Principle

Nova should keep:

Code and architecture

separate from

Private university content.

This separation improves:

- security
- privacy
- portability
- maintainability
- future deployment options