# Guide: How to Decide if a Software Product Is Ready to Release

*Intern reference guide. Last updated: November 2026.*

---

## How to Read This Guide

Every item has a label that shows where it comes from:

| Label | Meaning |
|---|---|
| **[ISTQB]** | From the ISTQB® Certified Tester Foundation Level (CTFL) Syllabus v4.0.1. Checked against the syllabus text. |
| **[ISO 29119]** | A concept from the ISO/IEC/IEEE 29119 series of software testing standards. General concept only, not copied from the standard text. |
| **[Industry practice]** | Common good practice in software teams. Not defined by one specific standard. |
| **[Example]** | A sample value chosen for this guide. **Your project must set its own values** in the Test Plan. |

> **Important:** Items marked **[Industry practice]** and **[Example]** are useful, but they are not "the standard". Do not present them as official rules.

---

## 1. The Key Idea: Exit Criteria Decide Readiness

- **[ISTQB]** Exit criteria define what must be achieved before an activity can be called complete.
- **[ISTQB]** **[ISO 29119]** Exit criteria are set during **test planning** and written in the **Test Plan**.
- **[ISTQB]** In Agile teams:
  - Exit criteria are called the **Definition of Done**.
  - Entry criteria for a user story are called the **Definition of Ready**.
- **[ISTQB]** There are two kinds of exit criteria:
  - **Measures of thoroughness**: coverage achieved, number of unresolved defects, defect density, number of failed test cases
  - **Yes/no checks**: planned tests executed, static testing done, all defects reported, regression tests automated
- **[Industry practice]** If the Test Plan has no clear exit criteria, add them **before** testing ends. Otherwise there is nothing objective to measure against.

---

## 2. Release Readiness Criteria

**[ISTQB]** groups test metrics into seven areas. Use them as your checklist. The example criteria under each area are **[Example]** values.

### 2.1 Project progress
- **[ISTQB]** Task completion, resource usage, test effort
- **[Example]** All planned test tasks for the release are finished

### 2.2 Test progress
- **[ISTQB]** Test implementation and environment readiness, tests run or not run, passed or failed, execution time
- **[Example]** 100% of planned tests run
- **[Example]** 95% or more overall pass rate
- **[Example]** 100% of high-risk / critical tests passed
- **[Industry practice]** No test is still "Blocked" without an approved reason

### 2.3 Product quality
- **[ISTQB]** Availability, response time, mean time to failure
- **[Example]** Response time under 2 seconds (NFR-003)
- **[Industry practice]** Security testing done, with no open high-risk findings
- **[Industry practice]** Usability, compatibility and accessibility checks done, if they were in scope

### 2.4 Defects
- **[ISTQB]** Number and priority of defects found or fixed, defect density, defect detection percentage
- **[Example]** 0 open critical defects
- **[Example]** 0 open high-priority defects, or only ones with an approved workaround
- **[Example]** 10 or fewer open minor defects, logged for a later release
- **[Industry practice]** All "Fixed" defects have been retested and closed
- **[Industry practice]** The number of new defects found each day is going down, not up

### 2.5 Risk
- **[ISTQB]** Residual risk level
- **[Example]** No open high-level product risks in the risk register

### 2.6 Coverage
- **[ISTQB]** Requirements coverage, code coverage
- **[Example]** 100% requirements coverage
- **[Example]** 80% or more code coverage

### 2.7 Cost
- **[ISTQB]** Cost of testing, organizational cost of quality
- **[Example]** Testing stayed within budget, or any overrun was approved

### 2.8 Regression, stability and release preparation
- **[ISTQB]** Running dynamic tests, including regression tests, is one way to reduce risk.
- **[Industry practice]** A full regression run passed on the **final release build**, not an older one
- **[Industry practice]** Smoke tests passed in a production-like (staging) environment
- **[Industry practice]** Release notes are ready, including known issues
- **[Industry practice]** A rollback plan exists
- **[Industry practice]** Sign-off from the people named in the plan (for example QA lead, product owner, project manager)

---

## 3. Traceability and Risk

### Traceability
- **[ISTQB]** **[ISO 29119]** Traceability links requirements (the test basis) to test cases, test results and defects.
- **[ISTQB]** Linking test cases to requirements shows whether the requirements are covered.
- **[ISTQB]** Linking test results to risks helps you judge the **residual risk** in the product.
- **[Industry practice]** Every `FR-xxx` and `NFR-xxx` requirement should have a linked test case with a final result.

### Risk-based testing
- **[ISTQB]** A risk has a **likelihood** and an **impact**. Together they give the **risk level**. Higher levels need more attention.
- **[ISTQB]** Risk-based testing means you choose, prioritize and manage test activities based on risk analysis.
- **[ISTQB]** Ways to respond to a risk:
  - Mitigation by testing
  - Risk acceptance
  - Risk transfer
  - Contingency planning
- **[Industry practice]** Before release, check the risk register:
  - Have all high-level risks been mitigated by testing?
  - Has a stakeholder **accepted** any remaining (residual) risk?

---

## 4. Test Reports

### Test progress report (regular, for example daily or weekly)
**[ISTQB]** Typical contents:
- Testing period
- Progress against the schedule, including important deviations
- Impediments and their workarounds
- Test metrics
- New or changed risks
- Testing planned for the next period

### Test completion report (once, at the end)
- **[ISO 29119]** The Test Completion Report is one of the test documents defined in ISO/IEC/IEEE 29119-3.
- **[ISTQB]** Test completion happens at milestones such as the end of a test level, an iteration, a project, a release or a maintenance release.
- **[ISTQB]** Typical contents:
  - Test summary
  - Evaluation of testing and product quality against the Test Plan's objectives and exit criteria
  - Deviations from the plan (schedule, duration, effort)
  - Impediments and workarounds
  - Test metrics
  - Unmitigated risks and unfixed defects
  - Lessons learned
- **[Industry practice]** End the report with a clear recommendation (see Section 5).

### Template: exit criteria evaluation table
**[Industry practice]** table format. All values are **[Example]**.

| Metric group | Exit criterion | Target | Actual | Met? |
|---|---|---|---|---|
| Test progress | Planned tests executed | 100% | 100% | ✅ |
| Test progress | Overall pass rate | ≥ 95% | 97% | ✅ |
| Test progress | High-risk tests passed | 100% | 100% | ✅ |
| Coverage | Requirements coverage | 100% | 100% | ✅ |
| Defects | Open critical defects | 0 | 0 | ✅ |
| Defects | Open high-priority defects | 0 | 2 | ❌ |
| Product quality | Response time (NFR-003) | < 2 s | 1.4 s | ✅ |
| Risk | Open high-level product risks | 0 | 0 | ✅ |

---

## 5. Making the Release Decision

> **Note:** The labels **Go / Go with conditions / No-Go** are **[Industry practice]**. ISTQB does not use these exact words, but the logic behind them follows ISTQB.

| Decision | When | Source of the logic |
|---|---|---|
| **Go** | All exit criteria (or the Definition of Done) are met. | **[ISTQB]** |
| **Go with conditions** | Some criteria are not met, but stakeholders have reviewed the risk and **formally accepted** it. | **[ISTQB]** (risk acceptance) |
| **No-Go** | Criteria are not met and the risk is not accepted. Test control takes corrective action. | **[ISTQB]** (test control) |

More details:
- **[ISTQB]** Running out of time or budget **can** be a valid exit criterion, but **only** if stakeholders have reviewed and accepted the risk of releasing without more testing.
- **[ISTQB]** Test control actions include:
  - Reprioritizing tests
  - Re-evaluating entry or exit criteria
  - Changing the schedule
  - Adding resources
- **[Example]** "Go with conditions": 2 high-priority defects have workarounds, and a fix is planned for the next patch.

---

## 6. After the Decision: Test Completion Activities

**[ISTQB]** When testing ends:
- Turn unresolved defects into **change requests** or **product backlog items**
- Archive reusable testware, or hand it over to the right teams
- Shut down the test environment to an agreed state
- Review the test activities for **lessons learned**
- Create the **test completion report** and share it with stakeholders

---

## 7. Two ISTQB Principles to Remember

- **[ISTQB] Exhaustive testing is impossible.**
  - You cannot test everything. Use test techniques, test case prioritization and risk-based testing to focus your effort.
  - So "ready" never means "fully tested". It means **"the agreed criteria are met"**.
- **[ISTQB] Absence-of-defects fallacy.**
  - A system can meet every requirement and still fail to meet user needs or business goals.
  - So you need **validation** as well as verification. Check acceptance test results and user feedback, not only the bug count.

---

## 8. Warning Signs That the Product Is NOT Ready

- **[ISTQB]** Exit criteria were changed without stakeholder review (ISTQB requires stakeholders to accept the risk)
- **[ISTQB]** Requirements have no linked tests (gaps in traceability mean coverage is unknown)
- **[ISTQB]** Time or budget ran out, but nobody formally accepted the risk
- **[Industry practice]** Exit criteria were never defined
- **[Industry practice]** High-level risks in the risk register are still open
- **[Industry practice]** Defect severity or priority was lowered just to meet the criteria
- **[Industry practice]** Defect numbers are still rising near the release date
- **[Industry practice]** The regression run was done on an older build, not the final one
- **[Industry practice]** Nobody is willing to sign off

---

## 9. Quick Release Readiness Checklist

- [ ] Exit criteria (or Definition of Done) are written in the Test Plan **[ISTQB]**
- [ ] Each exit criterion has a target and an actual value **[Industry practice]**
- [ ] Requirements coverage is checked with the traceability matrix **[ISTQB]**
- [ ] Residual risks are listed and accepted by stakeholders **[ISTQB]**
- [ ] Unfixed defects are listed in the test completion report **[ISTQB]**
- [ ] Regression passed on the final build **[Industry practice]**
- [ ] Release notes and rollback plan are ready **[Industry practice]**
- [ ] Sign-off is recorded **[Industry practice]**

---

## Sources

- [ISTQB® official website](https://istqb.org/)
- [ISTQB® CTFL v4.0 certification page](https://istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/)
- [ISTQB® CTFL Syllabus v4.0.1 (PDF)](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf)
  - Section 1.3: Testing principles
  - Section 1.4: Test activities, test completion, traceability
  - Section 5.1.3: Entry criteria and exit criteria
  - Section 5.2: Risk management
  - Section 5.3: Test monitoring, test control and test completion
- [ISO/IEC/IEEE 29119-3:2021, Test documentation (ISO page)](https://www.iso.org/standard/79429.html)
