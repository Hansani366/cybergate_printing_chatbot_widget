# Guide: How to Prepare Software QA Documents

*Intern reference guide. Last updated: November 2026.*

---

## 1. Two Kinds of QA Documents

"QA document" can mean two different things. Each one has its own standard.

| Document | What it covers | Standard |
|---|---|---|
| **Software Quality Assurance Plan (SQAP)** | *How quality is managed* across the whole project | **IEEE 730-2026** |
| **Test documentation** (Test Plan, Test Cases, Test Reports) | *How the software is tested* | **ISO/IEC/IEEE 29119-3:2021** |

- Most professional projects use **both**.
- The SQAP is the top-level document. The test documents sit under it.

---

## 2. Part A: Software Quality Assurance Plan (IEEE 730)

### About the standard
- The newest edition is **IEEE 730-2026**. It replaced IEEE 730-2014.
- It sets out the requirements for starting, planning, controlling and carrying out SQA processes on a software development or maintenance project.
- It can be scaled. For non-critical software, or software that is already built, you may apply only part of it.

### SQA Plan format
*(Based on the IEEE 730 structure. Check the 2026 text for exact clause names.)*

1. **Purpose and scope**: the product, the project and what the plan covers
2. **References**: standards, contracts, the SRS and other related documents
3. **Definitions and acronyms**
4. **SQA organization and roles**: who is responsible for quality, and how independent they are
5. **Standards, practices and conventions**: coding standards, documentation standards, naming rules
6. **Product assurance**: how we check that deliverables (code, documents) meet their requirements
7. **Process assurance**: how we check that the team follows the agreed processes
8. **Reviews and audits**: code reviews, design reviews, process audits, and when they happen
9. **Testing approach**: a summary, with a link to the detailed Test Plan
10. **Problem reporting and corrective action**: how defects are logged, tracked and closed
11. **Tools, techniques and methods**: test tools, static analysis, CI pipelines
12. **Metrics**: for example, defect density, test coverage, escaped defects
13. **Supplier and subcontractor control**
14. **Records**: what is kept, where it is kept and for how long
15. **Training**
16. **Risk management**: quality risks and how we reduce them

---

## 3. Part B: Test Documentation (ISO/IEC/IEEE 29119-3)

### About the standard
- The current edition is **ISO/IEC/IEEE 29119-3:2021**.
- It gives test documentation templates that any organization, project or testing activity can use.
- It replaced the older **IEEE 829-2008** standard.
- It works with any development model (Agile, Waterfall and others).
- It covers:
  - Functional and non-functional testing
  - Manual and automated testing
  - Scripted and unscripted testing

### The document set it defines

**Organization level**
- Test Policy
- Organizational Test Practices

**Project and management level**
- Test Plan
- Test Status Report
- Test Completion Report

**Test execution level**
- Test Design (Test Model) Specification
- Test Case Specification
- Test Procedure Specification
- Test Data Requirements
- Test Environment Requirements
- Test Execution Log
- Incident (Defect) Report

---

## 4. Test Plan Format

1. **Context**
   - Scope
   - Test items
   - Test basis (for example, the SRS)
   - Assumptions and constraints
   - Stakeholders
2. **Communication**: how and when test status is reported
3. **Risk register**: product risks and project risks
4. **Test strategy**
   - Test levels and types (unit, integration, system, acceptance, performance, security)
   - Test design techniques
   - Entry and exit (completion) criteria
   - Test data and test environment
   - Regression and retesting approach
   - Suspension and resumption criteria
   - Metrics to collect
5. **Test activities and estimates**
6. **Staffing**: roles, responsibilities, training needs
7. **Schedule and milestones**

---

## 5. Test Case Template

| Field | Description |
|---|---|
| Test Case ID | Unique ID, for example `TC-001` |
| Title | Short name of the test |
| Objective | What the test checks |
| Requirement ID | The SRS requirement it tests, for example `FR-001` |
| Priority | High / Medium / Low |
| Preconditions | What must be true before the test starts |
| Test Steps | Numbered steps to follow |
| Test Data | Input values to use |
| Expected Result | What should happen |
| Actual Result | What really happened |
| Status | Pass / Fail / Blocked |
| Tester and Date | Who ran it and when |

---

## 6. Defect (Incident) Report Template

| Field | Description |
|---|---|
| Defect ID | Unique ID, for example `BUG-001` |
| Title | Short, clear summary of the problem |
| Date Found | When it was found |
| Environment | OS, browser, device, build version |
| Steps to Reproduce | Numbered steps so anyone can repeat it |
| Expected Result | What should happen |
| Actual Result | What really happened |
| Severity | Critical / Major / Minor / Trivial (impact on the system) |
| Priority | High / Medium / Low (how soon it must be fixed) |
| Attachments | Screenshots, logs, videos |
| Related Test Case | For example `TC-001` |
| Status | New / Open / In Progress / Fixed / Retest / Closed |
| Assigned To | Who will fix it |

---

## 7. Practical Tips

- Keep a **traceability matrix**:
  - It links **SRS requirement IDs**, **test case IDs** and **defect IDs**.
  - It shows that every requirement has been tested.
- **Agile teams** often use a lighter version:
  - One short SQA Plan
  - One Test Plan per release
  - Test cases kept in a tool such as Jira, TestRail or Azure DevOps
- Write defect reports that **anyone can reproduce**. A bug that cannot be reproduced usually cannot be fixed.
- Keep **severity** and **priority** separate. A typo on the home page is low severity but may be high priority.
- For a professional tester certification, **ISTQB** is the most widely recognized program. It uses the same terms as ISO 29119.

---

## 8. Quick Checklist Before You Submit QA Documents

- [ ] Every test case links to at least one requirement ID
- [ ] Every requirement is covered by at least one test case
- [ ] Each test case has a clear expected result
- [ ] Entry and exit criteria are defined in the Test Plan
- [ ] Defect reports include steps to reproduce and environment details
- [ ] Severity and priority are set for every defect
- [ ] The traceability matrix is up to date
- [ ] A reviewer has checked the documents

---

## Sources

- [IEEE 730-2026, Standard for Software Quality Assurance Processes (IEEE page)](https://standards.ieee.org/ieee/730/10854/)
- [IEEE 730-2026 (ANSI Webstore)](https://webstore.ansi.org/standards/ieee/ieee7302026)
- [ISO/IEC/IEEE 29119-3:2021, Test documentation (ISO page)](https://www.iso.org/standard/79429.html)
- [IEEE 29119-3-2021 (IEEE page)](https://standards.ieee.org/ieee/29119-3/7499)
