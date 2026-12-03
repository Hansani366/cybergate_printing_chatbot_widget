# Guide: How to Prepare a Software Requirements Document (SRS)

*Intern reference guide. Last updated: November 2026.*

---

## 1. The Standard We Follow

- The main international standard is **ISO/IEC/IEEE 29148:2018**, "Systems and software engineering: Life cycle processes: Requirements engineering".
- ISO reviewed and confirmed this edition in 2024, so it is still the current version.
- It replaced the older, well-known **IEEE 830-1998** (and also IEEE 1233 and IEEE 1362).
  - Many templates online still say "IEEE 830". They are outdated, but their structure is very similar.
- A new (third) edition of 29148 is being drafted. Until it is published, use the 2018 edition.
- For quality requirements (performance, security, usability and so on), we also use **ISO/IEC 25010**. It gives a standard list of software quality attributes.

---

## 2. SRS Document Format

Use the structure below for every SRS.

### 1. Introduction
- **Purpose**: why this document exists and who should read it
- **Scope**: what the product will do and what it will **not** do
- **Product overview**:
  - Product perspective (how it fits with other systems)
  - Main product functions (short summary)
  - User characteristics (who the users are, their skill level)
  - Limitations
- **Definitions, acronyms and abbreviations**

### 2. References
- Other documents, standards and contracts that this SRS depends on

### 3. Specific Requirements (the main part)
- **External interfaces**: user, hardware, software and communication interfaces
- **Functional requirements**: what the system must do
- **Usability requirements**
- **Performance requirements**: speed, capacity, response time
- **Logical database requirements**
- **Design constraints**
- **Standards compliance**
- **Software system attributes**:
  - Reliability
  - Availability
  - Security
  - Maintainability
  - Portability
- **Supporting information**: for example, use cases or diagrams

### 4. Verification
- How each requirement will be checked:
  - Test
  - Inspection
  - Analysis
  - Demonstration

### 5. Appendices
- Assumptions and dependencies
- Glossary and acronyms
- **Traceability matrix**: links each requirement to its source and to its test

---

## 3. Rules for Writing Good Requirements

### Every requirement must be:
- **Necessary**: it is really needed
- **Unambiguous**: it can only be read one way
- **Singular**: it states one thing, not several
- **Feasible**: it can be built with the time and budget we have
- **Verifiable**: it can be tested or measured
- **Correct and complete**: it reflects real needs, with nothing missing

### Writing conventions
- Give every requirement a **unique ID**:
  - Functional requirements: `FR-001`, `FR-002`, ...
  - Non-functional requirements: `NFR-001`, `NFR-002`, ...
- Use these keywords with care:
  - **shall** = required
  - **should** = desirable
  - **may** = optional
- Use **numbers**, not vague words.
  - Bad: "The system shall be fast."
  - Good: "The system shall return search results within 2 seconds for 95% of requests."
- Follow this sentence pattern:
  - *[Condition] + [Subject] + shall + [Action] + [Object] + [Constraint]*
  - Example: "When a user submits the login form, the system shall verify the credentials within 1 second."

### Words to avoid (they are not testable)
- fast, easy, user-friendly, flexible, robust, etc., as appropriate, and/or, normally, usually, support (without details)

---

## 4. Other Formats You May See

- **Volere template**: a popular, practical alternative with a ready-made structure.
- **Agile user stories**: many teams write features as:
  - "As a *[type of user]*, I want *[goal]* so that *[reason]*."
  - Each story has **acceptance criteria**.
- Many organizations **combine both**:
  - A light SRS for non-functional requirements and constraints
  - User stories for features

---

## 5. Quick Checklist Before You Submit an SRS

- [ ] Every requirement has a unique ID
- [ ] Every requirement uses "shall", "should" or "may" correctly
- [ ] No vague words (fast, easy, user-friendly)
- [ ] Every requirement can be tested or measured
- [ ] Each requirement states only one thing
- [ ] Scope clearly says what is **out of scope**
- [ ] Definitions section explains all acronyms
- [ ] Traceability matrix is complete
- [ ] A reviewer has checked the document

---

## Sources

- [ISO/IEC/IEEE 29148:2018 (ISO page)](https://www.iso.org/standard/72089.html)
- [ISO/IEC/IEEE DIS 29148, next edition draft (ISO page)](https://www.iso.org/standard/94091.html)
- [IEEE 29148-2011, which replaced IEEE 830-1998 (IEEE page)](https://standards.ieee.org/ieee/29148/5289/)
