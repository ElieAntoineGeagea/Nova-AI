# Nova AI Metadata Schema

Nova AI should attach structured metadata to academic information whenever possible.

Metadata allows Nova to retrieve the correct information without relying only on filenames or semantic similarity.

---

## Core Metadata

Each academic document should eventually support fields such as:

- `document_id`
- `course_id`
- `document_type`
- `title`
- `source`
- `source_priority`
- `semester`
- `academic_year`
- `professor`
- `date_created`
- `date_received`
- `original_filename`
- `language`

---

## Example

A Web Programming lecture may be represented as:

```yaml
document_id: "web-lecture-04"
course_id: "web-programming"
document_type: "lecture"
title: "Layout with Flexbox"
source: "moodle"
source_priority: 1
semester: "current"
academic_year: "2026-2027"
professor: null
date_created: null
date_received: "2026-09-18"
original_filename: "04 - Layout with Flexbox.pdf"
language: "en"