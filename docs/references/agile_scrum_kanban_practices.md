# Agile Practices at Cybergate: Scrum Ceremonies and Kanban Boards

This guide shows how the Cybergate team runs its projects. The team follows the Agile way of working. It uses **Scrum ceremonies** to plan and review the work. It uses **Kanban boards** to track each task from start to finish. This mix is often called **Scrumban**.

Use this guide in these places:

- diary entries (one short line for each ceremony)
- Chapter 2 of the report (Internship Activities)
- Chapter 5 of the report (Professional Practices)
- Chapter 7 of the report (Challenges and How You Overcame Them)

## 1. Key Terms

| Term | Meaning |
| --- | --- |
| Agile | A way of building software in small steps with frequent feedback. It comes from the Agile Manifesto (2001). |
| Scrum | An Agile method with fixed time boxes called sprints. It sets roles and events and artifacts. |
| Kanban | An Agile method that shows work as cards on a board. It limits how many tasks are in progress at the same time. |
| Scrumban | A mix of Scrum and Kanban. The team keeps the Scrum events and tracks work on a Kanban board. |
| Sprint | A fixed period of work. At Cybergate one sprint is one week (Monday to Friday). |
| Backlog | The ordered list of all features and fixes for a product. |
| Card | One task on the Kanban board. In GitLab a card is an issue. |
| WIP limit | The largest number of cards allowed in a column at one time. WIP means "work in progress". |

## 2. Why the Team Uses Both

Scrum alone did not fit every week. Client bugs often came in during a sprint. Strict Scrum asks the team to wait for the next sprint. That was too slow for a live voice agent or a hosted chat app.

Kanban alone did not fit either. The team needed a fixed time each week to plan and to show a demo to the Tech Lead.

So the team uses both:

- **Scrum** gives the weekly rhythm. Planning happens on Monday. The review and the retrospective happen on Friday.
- **Kanban** gives the daily flow. Urgent bugs can join the board at any time. WIP limits stop people from starting too many tasks.

## 3. Roles

| Role | Who | Main duties |
| --- | --- | --- |
| Tech Lead | Chanaka Bandara | Gives all projects to the team. Orders the backlog. Accepts or rejects work in the sprint review. Coaches the Scrum Master of the sprint. |
| Scrum Master | One team member for each sprint. The role rotates around the team. | Runs the ceremonies. Keeps the board up to date and watches the WIP limits. Removes blockers or takes them to the Tech Lead. |
| Developers | Interns and team members | Design the UI/UX. Build and test the features. Move their own cards on the board. |
| QA | Team members on QA duty | Test each card in the QA column. Attach test reports and logs. Move the card to Done or back to In Progress. |
| Client | For example the client of a voice or chat project | Gives requirements and feedback. Reports bugs after a release. |

The Tech Lead does the work of the Scrum Product Owner. The Scrum Master role rotates around the team. Each sprint one team member takes it. Interns also get a turn. So every member learns to run the ceremonies and to support the team. The Tech Lead coaches the Scrum Master during that sprint.

The intern was the Scrum Master for one sprint in week 22 (26-10-2026 to 01-11-2026).

## 4. The Weekly Sprint

One week is one sprint. The default pattern is below.

| Day | Event | Output |
| --- | --- | --- |
| Monday | Sprint planning | Cards for the week move from Backlog to To Do |
| Tuesday to Friday | Daily stand-up | Blockers are found and shared |
| Mid-week | Backlog refinement (when a new product starts) | New cards with clear acceptance criteria |
| Friday | Sprint review | A demo to the Tech Lead |
| Friday | Sprint retrospective | One or two actions to improve next week |

### Public holidays

If a ceremony falls on a public holiday it moves to the next working day. For example:

- If Monday is a holiday then sprint planning runs on Tuesday.
- If Friday is a holiday then the review and the retrospective run on Thursday.

Weeks 13 and 26 of the internship need this change. See `plan/diary_plan.md` for the dates.

## 5. Scrum Ceremonies in Detail

### 5.1 Sprint planning (Monday)

**Purpose:** choose the work for the week.

**Who:** the Tech Lead and all developers and QA.

**Length:** about 30-60 minutes.

**Steps:**

1. The Tech Lead shows the top cards in the Backlog column.
2. The team checks that each card is ready (see Section 7.1).
3. Each developer picks cards that fit the week.
4. The team moves the chosen cards to the To Do column.
5. The team sets the sprint goal in one sentence.

**Example sprint goal:** "Users can ask the SLT chat agent about broadband packages and get correct prices."

### 5.2 Daily stand-up (Tuesday to Friday)

**Purpose:** share progress and find blockers early.

**Who:** all developers and QA. The Tech Lead joins when possible.

**Length:** 15 minutes or less.

The team stands in front of the board. In WFH days the team shares the board on a call. Each member answers three questions:

1. What did I finish yesterday?
2. What will I work on today?
3. What blocks me?

**Rules:**

- Talk about the cards and not about people.
- Do not solve big problems in the stand-up. Agree on a short follow-up call instead.
- Move the card to the right column before the stand-up starts.

### 5.3 Backlog refinement (mid-week)

**Purpose:** prepare cards for the next sprint.

**When:** mid-week when a new product starts. Otherwise only when the backlog needs it.

**Steps:**

1. Read the requirement document (SRS) and the Industry Scoping Document (ISD) of the product.
2. Split each large feature into cards that one person can finish in one to three days.
3. Write acceptance criteria for each card.
4. Add labels and the SRS requirement ID to each card.
5. Order the cards by value and risk.

### 5.4 Sprint review (Friday)

**Purpose:** show the finished work and get feedback.

**Who:** the team and the Tech Lead. The client joins for some products.

**Steps:**

1. Each developer shows a live demo of the cards in the Done column.
2. QA shares the test report of the week.
3. The Tech Lead accepts the work or asks for changes.
4. Rejected cards go back to To Do with a comment.
5. New ideas from the demo become new cards in the Backlog.

### 5.5 Sprint retrospective (Friday)

**Purpose:** improve how the team works.

**Length:** about 30 minutes.

The team answers three questions:

1. What went well?
2. What did not go well?
3. What will we change next week?

The team writes one or two actions. Each action becomes a card with an owner. The team checks these actions in the next retrospective.

**Example action:** "SIP trace files were hard to find. From next week QA attaches the trace to the card."

## 6. The Kanban Board

The team uses **GitLab issue boards**. Each project has its own board. Each card is a GitLab issue. A card moves when its list label changes.

### 6.1 Columns

| Column | Meaning | WIP limit (team guide value) |
| --- | --- | --- |
| Backlog | All known work for the product. Ordered by the Tech Lead. | No limit |
| To Do | Work chosen in sprint planning for this week | Set in sprint planning |
| In Progress | Work that a developer is doing now | 2 cards per person |
| Code Review | A merge request is open and waits for review | 3 cards |
| QA | The feature is on the QA build and waits for testing | 3 cards |
| Done | Reviewed and tested and merged. Meets the Definition of Done. | No limit |

The WIP limits are team values. They are not a standard. The team can change them in a retrospective.

### 6.2 Labels

GitLab scoped labels use `::` between the group and the value. The team uses these labels:

| Group | Labels |
| --- | --- |
| Type | `type::feature` and `type::bug` and `type::research` and `type::deployment` |
| Area | `area::ui-ux` and `area::backend` and `area::ai-agent` and `area::workflow` and `area::qa` |
| Priority | `priority::urgent` and `priority::high` and `priority::normal` |
| Status | `blocked` |

### 6.3 What a card contains

Each card has these parts:

- **Title:** a short action. For example "Add silence timeout to the voice agent".
- **Description:** what to build and why.
- **Requirement ID:** the SRS ID that the card covers.
- **Acceptance criteria:** a checklist that QA can test.
- **Assignee:** one person.
- **Labels:** type and area and priority.
- **Links:** the branch and the merge request and the test report.

**Example card:**

```markdown
### Add silence timeout to the voice agent

Requirement: FR-12 (from the SRS)

The agent waits forever when the caller says nothing.
It must end the call politely after 20 seconds of silence.

Acceptance criteria:
- [ ] The agent asks "Are you still there?" after 10 seconds of silence.
- [ ] The agent ends the call after 20 seconds of silence.
- [ ] The Docker logs show the timeout event.
- [ ] QA attaches the SIP trace of a test call.
```

### 6.4 Rules for moving cards

- Pull work. Take a new card from To Do only when you have space under your WIP limit.
- Move your own card as soon as its state changes.
- Never skip Code Review or QA.
- If you are stuck for more than half a day add the `blocked` label. Then say it in the next stand-up.
- If QA finds a problem the card goes back to In Progress with a comment. The comment links the logs or the screenshot.
- Only QA moves a card from QA to Done.

## 7. Definitions

### 7.1 Definition of Ready

A card can move from Backlog to To Do only when:

- [ ] The title and the description are clear.
- [ ] The card links to an SRS requirement ID.
- [ ] The acceptance criteria are written.
- [ ] The card is small enough for one to three days.
- [ ] The team knows the rules of the ISD that apply to the card.

### 7.2 Definition of Done

A card can move to Done only when:

- [ ] The code is on a branch that follows the naming rules in `cybergate_best_practices.md`.
- [ ] Another team member has reviewed and approved the merge request.
- [ ] The CI pipeline passes.
- [ ] QA has tested every acceptance criterion.
- [ ] The test evidence is on the card (test report and Docker logs and SIP traces where they apply).
- [ ] The UI matches the agreed design.
- [ ] The merge request is merged.

## 8. Urgent Bugs During a Sprint

Strict Scrum does not let new work enter a running sprint. The team allows it for urgent bugs. This is the Kanban part of the process.

1. The client or QA reports the bug.
2. The Tech Lead creates a card with `type::bug` and `priority::urgent`.
3. The card goes straight to the top of To Do.
4. The first free developer pulls it. The WIP limit still applies. So the developer may first finish or pause a normal card.
5. The fix follows the normal flow through Code Review and QA.
6. The team discusses the cause in the retrospective.

**Example:** in week 10 the silence timer of the WebXPay voice agent fired too early. It played the main menu while a caller was still thinking. The caller hung up. QA raised an urgent card with the call log. The team fixed it in the same week:

- The agent now repeats the waiting question instead of the menu.
- The first wait time went up from 5 seconds to 8 seconds.
- The wait times are now environment variables. The team can tune them without a new Docker image.

The team did not wait for the next sprint.

## 9. Link with Git and GitLab

- Each card has one branch. Name it with the rules in `cybergate_best_practices.md`.
- Write the issue number in the merge request title or description. For example `Closes #42`. GitLab then closes the issue when the merge request is merged.
- Tag release commits with the tag rules in `cybergate_best_practices.md`.
- The QA notice of a release lists the cards that the release contains.

## 10. Simple Measures

The team looks at these numbers in the retrospective. They help the team improve. They are not used to judge people.

| Measure | Meaning | How to read it |
| --- | --- | --- |
| Cards done | Cards that reached Done in the sprint | A sudden drop shows a problem worth discussing |
| Cycle time | Days from In Progress to Done for one card | Shorter is better. Long times show stuck work. |
| Blocked time | Days a card had the `blocked` label | Shows where the team waits for others |
| Bugs returned | Cards that went back from QA to In Progress | Many returns show unclear criteria or weak self-testing |

## 11. How to Show This in the Diary

- The Tech Lead introduced the intern to this way of working on Monday 03-08-2026 (start of week 10). Show the introduction on that day. Show ceremonies only from week 10 to week 26. Weeks 1-9 do not have them.
- Add one short line for a ceremony on the day it happens.
- Do not list the daily stand-up every day. Mention it only when it led to a decision or solved a blocker.
- Mention the board when a card moved in an important way. For example a card went back from QA.
- Say how the team solved each problem.

**Example lines:**

- "Sprint planning: moved the SIP trunk cards to To Do on the GitLab board."
- "Stand-up: raised the blocked LiveKit token card. The Tech Lead shared the new API key."
- "QA moved the payment menu card back to In Progress. The SIP trace showed a wrong DTMF code. I fixed the mapping and QA passed it."
- "Sprint review: showed the chat widget demo to the Tech Lead. The Tech Lead asked for a clearer error message."
- "Retrospective: agreed to attach Docker logs to every QA card."

## 12. How to Show This in the Report

**Chapter 2 (Internship Activities):** describe the weekly sprint and the board. Use one real example from a project. Say that the intern joined this way of working at the start of week 10 and followed it until the end.

**Chapter 5 (Professional Practices):** describe the following:

- the roles
- the five ceremonies
- the board columns and WIP limits
- the Definition of Ready and the Definition of Done
- the link with Git branches and merge requests

**Chapter 7 (Challenges):** describe one problem that the process helped to solve. For example urgent client bugs came in during a sprint. The team added an urgent lane to the board and fixed them in the same week.

**Chapter 6 (Application of Undergraduate Knowledge):** link this guide to the software engineering modules that taught Agile and Scrum.

## 13. References

- Agile Manifesto (2001): https://agilemanifesto.org
- The Scrum Guide (2020) by Ken Schwaber and Jeff Sutherland: https://scrumguides.org
- The Kanban Guide (2020) by Orderly Disruption Limited: https://kanbanguides.org
- Corey Ladas. *Scrumban: Essays on Kanban Systems for Lean Software Development* (2009)
- GitLab issue boards documentation: https://docs.gitlab.com/ee/user/project/issue_board.html
