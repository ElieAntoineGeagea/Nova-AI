# Nova AI Source Inventory

This file records the data sources available to Nova AI and their current integration status.

---

## 1. GitHub

### Purpose

Nova AI project development, including:

- Source code
- Documentation
- Architecture
- Configuration templates
- Development history

### Repository

`ElieAntoineGeagea/Nova-AI`

### Status

Connected.

### Access

GitHub connector is currently connected to ChatGPT.

### Important

GitHub must NOT contain:

- University course PDFs
- Personal academic files
- Passwords
- API keys
- Tokens
- Private `.env` files

---

## 2. Microsoft Teams

### Purpose

Future access to:

- Course announcements
- Professor messages
- Teams channels
- Shared course information
- Relevant files

### Status

Blocked / postponed.

### Reason

The university Microsoft account requires administrator approval for third-party access.

### Action

Do not attempt the Microsoft university connection until explicitly resumed.

---

## 3. University Outlook Email

### Purpose

Future access to:

- Professor emails
- University announcements
- Assignment information
- Exam information
- Deadline updates
- Administrative communication

### Status

Blocked / postponed.

### Reason

The university Microsoft account currently requires administrator approval.

---

## 4. Outlook Calendar

### Purpose

Future access to:

- University events
- Exams
- Meetings
- Deadlines
- Study planning

### Status

Blocked / postponed with the university Microsoft account.

---

## 5. SharePoint

### Purpose

Future access to Microsoft-hosted university files and Teams-related documents.

### Status

Blocked / postponed with the university Microsoft account.

---

## 6. Moodle

### Purpose

Moodle will eventually be one of Nova AI's most important university sources.

Potential information:

- Courses
- Lectures
- PDFs
- PowerPoints
- Assignments
- Deadlines
- Announcements
- Quizzes
- Grades
- Course resources

### Current Status

Not connected.

### Initial Strategy

During Nova V1, important Moodle documents may be manually downloaded and provided to Nova.

### Future Strategy

Preferred:

Moodle Web Services / official Moodle APIs.

Avoid fragile browser scraping when an official integration is available.

---

## 7. Google Drive

### Purpose

Can be used for:

- Personal university documents
- Project documents
- Notes
- Other academic files

### Status

Connected to ChatGPT.

### Rule

Only university-relevant folders/files should be used by Nova when necessary.

---

## 8. Google Calendar

### Purpose

Can support:

- Study scheduling
- Personal academic events
- Deadlines
- Exam planning

### Status

Connected to ChatGPT.

---

# Source Priority

Nova should generally prioritize sources in this order:

1. Official course material
2. Professor instructions and communications
3. Official university information
4. User academic material
5. Trusted academic/external sources
6. General web sources

See:

`docs/source-policy.md`

for the complete policy.

---

# Private Local Data

Private university content used by the future Nova application should remain outside Git tracking.

Planned local structure:

data/

- raw/
- processed/
- uploads/
- private/

These locations are protected through `.gitignore`.

---

# Current Integration Summary

| Source | Status |
|---|---|
| GitHub | Connected |
| Google Drive | Connected |
| Google Calendar | Connected |
| Microsoft Teams | Waiting for admin permission |
| University Outlook Email | Waiting for admin permission |
| Outlook Calendar | Waiting for admin permission |
| SharePoint | Waiting for admin permission |
| Moodle | Not connected yet |