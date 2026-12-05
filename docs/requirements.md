# Cybergate Printing Order Chatbot: Software Requirements Specification

| Item | Detail |
| --- | --- |
| Project | Cybergate Printing Order Chatbot |
| Company | Cybergate Services (Pvt) Ltd |
| Client | Cybergate Digital Media and Printing team (internal project) |
| Prepared by | Chanaka Bandara (Tech Lead) |
| Reviewed by | Not yet reviewed |
| Planned period | Week 16 to Week 18 (14-09-2026 to 04-10-2026) |
| Channel | Website chat widget and a full order page (not WhatsApp) |
| Standard | ISO/IEC/IEEE 29148:2018 |
| Status | Version 1.7 (waiting for review) |

### Version history

| Version | Date | Change |
| --- | --- | --- |
| 1.0 | 15-09-2026 | First draft after the requirement meeting with the printing team |
| 1.1 | 21-11-2026 | Stated that orders are recorded in Google Sheets for the first release. Added the later move to a CRM or an order management system (section 3.9.6). |
| 1.2 | 21-11-2026 | Added the price check feature (section 3.2.9). Customers can check the cost before they place an order. |
| 1.3 | 21-11-2026 | Changed the order register to a leads sheet. Price checks are recorded as unconverted leads. Orders are recorded as converted leads (section 3.2.10). |
| 1.4 | 21-11-2026 | Added the Industry Scoping Document as REF-11. |
| 1.5 | 04-12-2026 | NFR-023 now also puts the widget button and the chat frame inside a Shadow DOM. Website styles had changed their look. |
| 1.6 | 04-12-2026 | FR-019 and sections 3.9.4 and 3.9.5 now say that only the "Confirm order" button creates an order. The agent has no `create_order` tool. The tool list now has the seven tools of the code. |
| 1.7 | 04-12-2026 | Section 4.2: the test plan follows ISO/IEC/IEEE 29119-3 and not IEEE 730. IEEE 730 is for the QA plan. |

## 1. Introduction

### 1.1 Purpose

This document states the requirements of the Cybergate Printing Order Chatbot. It is the base for design and development. It is also the test basis for QA and user acceptance testing.

These people should read it:

- The Tech Lead who approves the requirements.
- The printing team who confirm the order details they need.
- The developers who build the chatbot and the order workflow.
- The QA tester who writes the test cases.

### 1.2 Scope

Cybergate offers offset and digital printing through its Digital Media and Printing service (REF-07). Today customers send print jobs by email or phone. The printing team often has to call them back to ask for missing details.

The Cybergate Printing Order Chatbot is a chat AI agent on the Cybergate website. A customer opens it from a chat widget. A chat widget is a small chat window that pops up from a round button at the bottom right corner of a web page. Some people also call it a "chat bubble" or a "chat launcher". The same chat also opens as a full web page.

The agent guides the customer through a printing order step by step. It collects these order details:

- The document to print.
- The material (paper type).
- The number of pages to print.
- Colour or black and white.
- The number of copies.

Customers can also check how much an order may cost before they place it. Then the agent shows a price estimate and an order summary. When the customer confirms the order an n8n workflow records it. The workflow also emails the printing team and the customer.

#### In scope

- A chat widget that any page of the Cybergate website can load with one script tag.
- A full order page that shows the same chat.
- A chat AI agent that takes printing orders in English.
- Document upload inside the chat.
- Automatic page count for uploaded files.
- A price estimate from a price table that the printing team manages.
- A price check that shows the cost before the customer places an order.
- An order number for each confirmed order.
- An n8n workflow that records leads in a Google Sheet and sends emails (week 17). Price checks are unconverted leads. Orders are converted leads.
- An order status check by order number.
- An admin page for the printing team.
- Hosting on a public URL with HTTPS.

#### Out of scope

- A WhatsApp bot. See section 3.9.1.
- Online card payment. The customer pays at pickup or by bank transfer for the first release.
- Delivery tracking. The first release supports pickup and a delivery address only.
- Graphic design work. The customer must upload a ready-to-print file.
- Large format and packaging printing. The printing team quotes these by phone.
- Answers in Sinhala or Tamil. This is a later feature.
- A native mobile app.
- A CRM or an order management system. Google Sheets holds the orders in the first release. A later release replaces it. See section 3.9.6.

### 1.3 Product Overview

#### 1.3.1 Product perspective

The chatbot is a new and separate system. It does not connect to any Cybergate accounting system. It runs next to the Cybergate website. The website only loads the widget script. All chat and order data stays on a server that Cybergate manages.

Today a print order needs many emails or calls. Customers forget to say the paper type or the colour mode. Some send a file without a page count. So the printing team spends time on follow-up calls. The chatbot asks for every detail before the order reaches the team.

#### 1.3.2 Product functions

- Open a chat from the website widget or the full order page.
- Take a printing order through a guided chat.
- Accept a document upload and count its pages.
- Show the materials and colour options as buttons.
- Show a price estimate and an order summary.
- Let a customer check the cost of an order without placing it.
- Create an order only after the customer confirms it.
- Record price checks as unconverted leads and orders as converted leads in a Google Sheet.
- Send order emails with an n8n workflow.
- Let a customer check the status of an order.
- Let the printing team manage orders and materials and prices.

#### 1.3.3 User characteristics

| User | Role in the system | Skill level |
| --- | --- | --- |
| Customer | Places an order through the chat. Checks order status. No login. | Uses a smartphone or a laptop. No technical training. |
| Printing staff | Views orders and downloads files. Changes the order status. | Uses web forms and email every day. |
| Admin | Does everything printing staff can do. Manages materials and prices and staff accounts. | Can manage web forms. No coding needed. |

#### 1.3.4 Limitations

- The price is an estimate. The printing team confirms the final price.
- Each chat reply depends on an external LLM API. If the API is down the agent cannot reply. The customer can still use the order form fallback (FR-028).
- The website owner must allow the widget script on cybergate.lk.

### 1.4 Definitions, Acronyms and Abbreviations

| Term | Meaning |
| --- | --- |
| Chat AI agent | A program that reads a message in plain language and replies with an LLM. |
| Chat widget | A small chat window that pops up from a button on a web page. The page loads it with one script tag. |
| Colour mode | Colour printing or black and white printing. |
| Function tool | A function that the LLM can ask the backend to run. An example is "calculate the price". |
| GSM | Grams per square metre. It shows how thick a paper is. |
| HTTPS | The secure version of HTTP. It encrypts traffic between the browser and the server. |
| Lead | A customer who showed interest in a print job. A lead is unconverted after a price check. It is converted when the customer places an order. |
| LangGraph | A Python library that builds an agent as a graph of steps. |
| LLM | Large language model. The AI model that reads text and writes replies. |
| Material | The paper or card that the job is printed on. An example is "80 gsm A4 bond paper". |
| n8n | A workflow automation tool. Each workflow is a chain of nodes. |
| Page range | The pages of a document that the customer wants to print. An example is "1-10". |
| SDLC | Software Development Life Cycle. The stages from planning to maintenance. |
| SRS | Software Requirements Specification. This document. |
| UAT | User acceptance testing. Real users test the system and sign off. |
| VPS | Virtual Private Server. A rented server in the cloud. |
| Webhook | A URL that receives data from another system when an event happens. |

## 2. References

| ID | Document |
| --- | --- |
| REF-01 | ISO/IEC/IEEE 29148:2018. Requirements engineering. |
| REF-02 | ISO/IEC 25010:2023. Product quality model. |
| REF-03 | IEEE 730. Software quality assurance processes. |
| REF-04 | ISO/IEC/IEEE 29119-3. Test documentation. |
| REF-05 | Cybergate best practices (`guidelines/cybergate_best_practices.md`). Git branch and tag names. |
| REF-06 | Cybergate release readiness guide (`guidelines/Release_Readiness_Guide.md`). |
| REF-07 | Cybergate solutions page. Digital Media and Printing: https://www.cybergate.lk/solutions/#fourth |
| REF-08 | SLT Sales Chat Web App SRS (`projects/chat/slt_chat_web_app/slt_chat_web_app_requirements.md`). Section 3.9.1 gives the WhatsApp pricing facts. |
| REF-09 | Chat AI agent build guide (`build/how_to_build_achat_ai_agent.md`). |
| REF-10 | Notes from the requirement meeting with the printing team in week 16 (14-09-2026). |
| REF-11 | Industry Scoping Document of this project (`INDUSTRY_SCOPE.md` in the same folder). It lists the industry rules and the scope of this release. |

## 3. Specific Requirements

### 3.1 External Interfaces

#### 3.1.1 User interfaces

The customer uses the chat widget or the full order page. Printing staff and the admin use the admin pages. Section 3.9.2 lists the screens.

#### 3.1.2 Hardware interfaces

The system has no special hardware. Customers need a laptop or a smartphone with a modern web browser. The server is a cloud VPS.

#### 3.1.3 Software interfaces

| Interface | Use |
| --- | --- |
| LLM API (Gemini Flash-Lite is proposed) | Writes the chat replies. Calls the function tools. |
| PostgreSQL | Stores chats and orders and the price table |
| File storage on the server | Stores uploaded documents |
| n8n | Runs the order recording workflow |
| Google Sheets | Holds the leads sheet for the first release. A CRM or an order management system replaces it later. |
| Gmail (through n8n) | Sends order emails to the printing team and the customer |
| Cybergate website | Loads the widget script |

#### 3.1.4 Communication interfaces

- The widget talks to the backend through a REST API over HTTPS.
- The backend streams agent replies to the widget over HTTPS.
- The widget uploads files to the backend over HTTPS.
- The backend sends each confirmed order to an n8n webhook over HTTPS.

### 3.2 Functional Requirements

Priority uses these keywords:

- **shall** = required (Must)
- **should** = desirable (Should)
- **may** = optional (Could)

#### 3.2.1 Chat widget and order page

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-001 | The website shall load the chat widget with one script tag. | Must |
| FR-002 | The widget shall show a round chat button at the bottom right corner of the page. | Must |
| FR-003 | When the customer clicks the button the chat window shall open as a side popup. | Must |
| FR-004 | The customer shall be able to close the popup and open it again without losing the chat. | Must |
| FR-005 | The system shall also show the same chat as a full page at its own URL. | Must |
| FR-006 | On a phone screen the widget shall open in full screen. | Should |
| FR-007 | The first message shall greet the customer and show three buttons: "Place an order" and "Check price" and "Check my order". | Should |

#### 3.2.2 Order taking agent

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-008 | The agent shall ask for the document to print. | Must |
| FR-009 | The agent shall ask for the material from the active materials list. | Must |
| FR-010 | The agent shall ask for colour or black and white. | Must |
| FR-011 | The agent shall ask for the number of copies. | Must |
| FR-012 | The agent shall ask if the customer wants all pages or a page range. It shall then work out the number of pages to print. | Must |
| FR-013 | The agent shall ask for the customer name and phone number and email address. | Must |
| FR-014 | The agent shall ask for pickup or delivery. For delivery it shall ask for the address. | Must |
| FR-015 | The widget shall show the material and colour options as buttons. The customer may also type the answer. | Must |
| FR-016 | The agent shall accept order details in any order. For example "20 copies in colour" in one message. | Must |
| FR-017 | The agent shall not create an order until all required details are collected. | Must |
| FR-018 | Before it creates an order the agent shall show an order summary card with a "Confirm order" button. | Must |
| FR-019 | The backend shall create the order only when the customer clicks "Confirm order" on the summary card. The agent shall have no tool that creates an order. | Must |
| FR-020 | The customer shall be able to change any detail before confirming. | Must |
| FR-021 | The agent shall answer short questions about the materials and the price. It shall not answer questions outside printing orders. | Must |
| FR-022 | The agent should ask for single-sided or double-sided printing. | Should |
| FR-023 | The agent should ask for the paper size from the sizes of the chosen material. | Should |
| FR-024 | The agent may ask for a binding option such as stapling or spiral binding. | Could |
| FR-025 | The agent may ask for a required date. | Could |

#### 3.2.3 Document upload

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-026 | The widget shall have an upload button for PDF and DOCX and JPG and PNG files. | Must |
| FR-027 | The system shall refuse files larger than 25 MB and other file types. It shall tell the customer why. | Must |
| FR-028 | The system shall count the pages of a PDF file automatically. Each image file shall count as one page. | Must |
| FR-029 | The agent shall tell the customer the page count and ask them to confirm it. | Must |
| FR-030 | The system should convert a DOCX file to PDF and count its pages. | Should |
| FR-031 | The system should detect if a page range is larger than the document. The agent should then ask again. | Should |
| FR-032 | The customer may upload more than one file in one order. | Could |

#### 3.2.4 Price estimate

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-033 | The system shall work out the estimate as pages to print × copies × price per page. | Must |
| FR-034 | The price per page shall come from the price table for the chosen material and colour mode. | Must |
| FR-035 | The LLM shall not work out the price itself. It shall call the price function tool. | Must |
| FR-036 | The summary card shall show the estimate in LKR with the note "Final price is confirmed by the printing team". | Must |
| FR-037 | The estimate should add the double-sided and binding prices when the customer chooses them. | Should |

#### 3.2.5 Order recording workflow (n8n)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-038 | The system shall give each confirmed order a unique order number such as `CP-2026-0001`. | Must |
| FR-039 | The backend shall save the order in PostgreSQL. Then it shall send the order to an n8n webhook. | Must |
| FR-040 | The n8n workflow shall record each order as a converted lead in the leads sheet in Google Sheets (section 3.2.10). | Must |
| FR-040A | Each row shall hold the lead ID and lead status and date and customer details. It shall also hold the material and colour mode and pages and copies and estimate. For a converted lead it shall also hold the order number and file link and order status. | Must |
| FR-041 | The n8n workflow shall email the printing team with the order details and a file download link. | Must |
| FR-042 | The n8n workflow shall email the customer an order confirmation with the order number. | Must |
| FR-043 | An AI node in the workflow shall check each order for unusual values. An example is 500 copies of a 300-page document. It shall add a warning to the team email. | Must |
| FR-044 | When a node of the workflow fails an Error Trigger branch in the same workflow shall email the Tech Lead. The workflow is set as its own error workflow. | Must |
| FR-045 | The backend should retry the webhook three times when n8n does not reply. | Should |
| FR-046 | The AI node should write a one-line job summary for the printing team. | Should |

#### 3.2.6 Order status

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-047 | A customer shall be able to check an order status with the order number and phone number. | Must |
| FR-048 | The order status shall be one of: Received or Printing or Ready or Completed or Cancelled. | Must |
| FR-049 | When the status changes to Ready the system should email the customer. | Should |

#### 3.2.7 Admin pages

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-050 | Printing staff and the admin shall log in with an email and a password. | Must |
| FR-051 | Printing staff shall see a list of orders with the newest first. | Must |
| FR-052 | Printing staff shall be able to open an order and download its files. | Must |
| FR-053 | Printing staff shall be able to change the order status. | Must |
| FR-054 | The admin shall be able to add and edit and turn off materials. | Must |
| FR-055 | The admin shall be able to edit the price per page for each material and colour mode. | Must |
| FR-056 | The admin shall be able to create and disable staff accounts. | Must |
| FR-057 | Printing staff should be able to filter orders by status and date. | Should |
| FR-058 | Printing staff should be able to read the chat of each order. | Should |
| FR-059 | The admin may see the number of orders and the LLM cost per day. | Could |

#### 3.2.8 Fallback order form

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-060 | When the LLM API fails the widget shall show a simple order form with the same fields. | Must |
| FR-061 | An order from the fallback form shall go through the same n8n workflow. | Must |

#### 3.2.9 Price check

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-062 | A customer shall be able to check the cost of a print job without placing an order. | Must |
| FR-063 | A price check shall not need a file or contact details. The customer shall give only the material and colour mode and number of pages and copies. | Must |
| FR-064 | The agent shall show a price breakdown. It shall list the price per page and pages and copies and extras and the total in LKR. | Must |
| FR-065 | The breakdown shall show the note "This is an estimate. Final price is confirmed by the printing team". | Must |
| FR-066 | The price check shall use the same price table and estimate function as an order (FR-033 to FR-035). | Must |
| FR-067 | A customer should be able to upload a file in a price check. The system should then use its page count. | Should |
| FR-068 | After a price check the agent should show a "Place this order" button. The order should reuse the details from the price check. | Should |
| FR-069 | The full order page should have a price calculator form. It should work without the LLM. | Should |
| FR-070 | The agent may compare the cost of two options when the customer asks. An example is colour and black and white. | Could |

#### 3.2.10 Leads in Google Sheets

The leads sheet is one tab in a Google Sheet. Each row is one lead. The "Lead status" column is "Unconverted" or "Converted".

| ID | Requirement | Priority |
| --- | --- | --- |
| FR-071 | When the agent shows a price breakdown the backend shall send the price check to an n8n webhook. | Must |
| FR-072 | The n8n workflow shall record each price check as a row with the lead status "Unconverted". | Must |
| FR-073 | The system shall keep one lead for each chat. A new price check in the same chat shall update the same row. It shall not add a new row. | Must |
| FR-074 | When a customer places an order after a price check the n8n workflow shall change that row to "Converted". It shall add the order number and the order details. | Must |
| FR-075 | When a customer places an order with no price check the n8n workflow shall add a new row with the lead status "Converted". | Must |
| FR-076 | Each converted row shall record the date of conversion. | Must |
| FR-077 | After a price check the agent should ask for a name and a phone number or email address so the team can follow up. The customer shall be able to skip this. | Should |
| FR-078 | The agent shall tell the customer why it asks for contact details before it saves them. | Must |
| FR-079 | An unconverted lead with no contact details shall still be recorded. Its contact columns shall stay empty. | Must |
| FR-080 | The leads sheet should have a second tab with the number of unconverted and converted leads per week and the conversion rate. | Should |

### 3.3 Usability Requirements

| ID | Area (ISO/IEC 25010:2023) | Requirement |
| --- | --- | --- |
| NFR-001 | Interaction capability | The widget and the order page shall work without side scrolling on screens from 360px wide. |
| NFR-002 | Interaction capability | In UAT a new customer shall place a 10-page order within 3 minutes without help. |
| NFR-003 | Interaction capability | The agent shall ask one question at a time. Each reply shall be at most three short sentences. |
| NFR-004 | Interaction capability | The widget shall not block the website content when it is closed. |

### 3.4 Performance Requirements

| ID | Area (ISO/IEC 25010:2023) | Requirement |
| --- | --- | --- |
| NFR-005 | Performance efficiency | For 95% of messages the first words of a reply shall appear within 3 seconds. |
| NFR-006 | Performance efficiency | The widget script shall be smaller than 100 KB. It shall not slow down the website page load by more than 0.5 seconds. |
| NFR-007 | Performance efficiency | For a 20 MB PDF the page count shall show within 10 seconds. |
| NFR-008 | Performance efficiency | The team email and the leads sheet row shall appear within 1 minute of the confirmation. A price check row shall appear within 1 minute of the breakdown. |
| NFR-009 | Functional correctness | In the 30-chat test set the agent shall collect all required details correctly in at least 28 chats. |

### 3.5 Logical Database Requirements

The system uses one PostgreSQL database.

| Table | Main fields | Rule |
| --- | --- | --- |
| chats | `id` `session_id` `started_at` `order_id` | One chat per widget session. |
| messages | `id` `chat_id` `sender` `text` `created_at` | Sender is `customer` or `agent`. |
| files | `id` `chat_id` `file_name` `file_type` `size_bytes` `page_count` `storage_path` | Deleted 30 days after the order is completed. |
| materials | `id` `name` `gsm` `sizes` `is_active` | Only active materials show in the chat. |
| prices | `material_id` `colour_mode` `price_per_page_lkr` `updated_at` | One row per material and colour mode. |
| orders | `id` `order_no` `customer_name` `phone` `email` `material_id` `colour_mode` `pages` `copies` `sides` `estimate_lkr` `delivery_type` `address` `status` `created_at` | Order number is unique. |
| leads | `id` `chat_id` `status` `customer_name` `phone` `email` `material_id` `colour_mode` `pages` `copies` `estimate_lkr` `order_id` `created_at` `converted_at` | Status is `unconverted` or `converted`. One lead per chat. |
| order_files | `order_id` `file_id` `page_range` | Links files to an order. |
| staff | `id` `email` `password_hash` `role` `is_active` | Role is `staff` or `admin`. |
| usage_costs | `date` `tokens_in` `tokens_out` `cost_usd` | One row per day. |

### 3.6 Design Constraints

- The chatbot shall be a website chat widget and a web page. Section 3.9.1 explains why it is not a WhatsApp bot.
- The system shall run in Docker containers on a cloud VPS.
- The order workflow shall run on the company n8n server.
- The price shall come from the price table and never from the LLM.
- The first release shall use manual deployment with Docker Compose.
- The first release shall record leads and orders in Google Sheets. The design shall allow a later move to a CRM or an order management system (section 3.9.6).

### 3.7 Standards Compliance

- This document follows ISO/IEC/IEEE 29148:2018 (REF-01).
- Quality requirements use the quality characteristics of ISO/IEC 25010:2023 (REF-02). Availability is part of Reliability. Confidentiality is part of Security. Flexibility was called Portability in the 2011 version.
- The QA plan follows IEEE 730 (REF-03). The test report follows ISO/IEC/IEEE 29119-3 (REF-04).
- Git branches and tags follow the Cybergate naming rules (REF-05).
- The release follows the Cybergate release readiness guide (REF-06).

### 3.8 Software System Attributes

| ID | Attribute | Requirement |
| --- | --- | --- |
| NFR-010 | Reliability | When the LLM API fails the widget shall switch to the fallback form (FR-060). |
| NFR-011 | Reliability | An order saved in PostgreSQL shall not be lost when n8n is down. The backend shall resend it later. |
| NFR-012 | Reliability | The database and the uploaded files shall be backed up once a day. |
| NFR-013 | Security | All traffic shall use HTTPS. |
| NFR-014 | Security | Uploaded files shall not be public. Download links shall need a staff login or a signed link that expires in 7 days. |
| NFR-015 | Security | API keys shall stay on the server. The browser shall never receive them. |
| NFR-016 | Security | The upload API shall check the real file type and not only the file name. |
| NFR-017 | Security | The chat API shall allow at most 30 messages per minute from one session. |
| NFR-018 | Security | Staff passwords shall be stored only as salted hashes. |
| NFR-019 | Security | Server logs shall not contain phone numbers or email addresses. |
| NFR-020 | Maintainability | The admin shall be able to change materials and prices without a code change. |
| NFR-020A | Maintainability | Only the n8n workflow shall write to the leads sheet. The chatbot backend shall not call Google Sheets directly. So a move to a CRM or an order management system shall change only the n8n workflow. |
| NFR-021 | Flexibility | The full system shall start on a new Linux server with one Docker Compose command. |
| NFR-022 | Flexibility | The widget shall work on the latest Chrome and Safari and Edge on a laptop. It shall also work on Chrome on Android and Safari on iPhone. |
| NFR-023 | Compatibility | The widget shall load the chat in an iframe. So the website CSS and scripts cannot break the chat and the chat cannot break the website. The widget button and the chat frame shall sit inside a Shadow DOM. So the website CSS cannot change their look. |
| NFR-024 | Compatibility | Order and price check events shall go to n8n as JSON through a webhook with a shared secret. A CRM shall be able to replace the Google Sheet later with no change to the backend. |
| NFR-025 | Flexibility | The n8n workflow shall export as one JSON file with its Error Trigger branch. The file shall import into another self-hosted n8n server. |

### 3.9 Supporting Information

#### 3.9.1 Channel decision: why a website chat widget

We looked at two channels. These were a WhatsApp bot and a website chat widget. We chose the website chat widget.

##### Why not WhatsApp

- **Cost per message:** A WhatsApp bot needs the WhatsApp Business Platform API from Meta. Meta charges for most messages that a business sends. The rates can change each quarter. REF-08 gives the details. One order takes about 10 to 15 messages. So each order would add to the Meta bill on top of the LLM cost.
- **Setup:** The WhatsApp API needs a verified Meta business account and a separate phone number. This takes time to approve.
- **Customers are already on the website:** Customers find the printing service on cybergate.lk (REF-07). A widget lets them order without leaving the page.
- **Better order screens:** The widget can show an upload progress bar and a page count and an order summary card. It can also open the fallback form when the LLM fails.

##### Why a website chat widget

- There is no cost per message apart from the LLM cost.
- All files and order data stay on a server that Cybergate manages.
- The same chat works as a widget and as a full page (FR-005).
- The team already built a web chat for the SLT project (REF-08). So it can reuse the chat screen parts.

#### 3.9.2 Screens and UI/UX notes

| Screen | Purpose |
| --- | --- |
| Chat button | Opens the widget from any website page |
| Chat popup | Guided order chat with buttons and file upload |
| Order summary card | Shows all details and the estimate. Has "Confirm order" and "Change" buttons. |
| Price check card | Shows the price breakdown and the estimate note. Has a "Place this order" button. |
| Price calculator | A simple form on the full order page. Shows the cost without the chat. |
| Order confirmed message | Shows the order number and the next steps |
| Order status | Customer enters the order number and phone number |
| Fallback order form | Same fields as the chat for when the LLM fails |
| Admin: orders | List and details of orders. Status change and file download. |
| Admin: materials and prices | Edit the materials list and the price table |
| Admin: staff | Create and disable staff accounts |

UI/UX design notes:

- Ask the printing team for the 10 most common order types. Use them for the test set.
- Draw user flows for a new order and a status check and the fallback form.
- Make wireframes and mockups in Figma before development.
- Use the Cybergate brand colours in the widget header and the chat button.
- Keep the popup about 380px wide and 600px tall on a laptop.
- Show quick reply buttons so the customer types less.
- Show a typing indicator while the agent writes.
- Show the file name and page count in a small card after each upload.

Example chat:

> **Agent:** Hi! I can help you place a printing order. Please upload the document you want to print.
>
> **Customer:** *(uploads `thesis.pdf`)*
>
> **Agent:** Thanks. Your file has 48 pages. Do you want to print all pages or only some?
>
> **Customer:** All pages. 3 copies in black and white.
>
> **Agent:** Got it. Which paper would you like? *(buttons for each active material)*

#### 3.9.3 Order details

The materials and prices below are for testing only. The printing team gives the real list in week 16 (Appendix F).

| Detail | Options |
| --- | --- |
| Material | Proposed: 80 gsm bond paper and 100 gsm bond paper. Glossy art paper and matte art paper. Art board. Sticker paper. |
| Paper size | A4 and A3 and A5 (depends on the material) |
| Colour mode | Colour or black and white |
| Sides | Single-sided or double-sided |
| Pages | All pages or a page range |
| Copies | 1 to 1000 |
| Binding | None or stapling or spiral binding |
| Delivery | Pickup or delivery to an address |

#### 3.9.4 Proposed system design

The team will confirm the final stack in the system design stage. This is the first proposal. It follows the chat AI agent build guide (REF-09).

| Layer | Proposed tool | Reason |
| --- | --- | --- |
| Chat widget | A small plain JavaScript file (`widget.js`) that opens the React chat page in an iframe. The button and the frame sit inside a Shadow DOM. | One script tag on any website page. The website CSS cannot break the chat or the button. |
| Order page and admin pages | React with Vite | The team used it for the SLT web app |
| Backend API | Python with FastAPI | Good LLM and file libraries |
| Agent logic | LangGraph with function tools | Clear steps and a saved order state |
| LLM | Gemini Flash-Lite | Good tool calling at a low price |
| Page count | pypdf for PDF and LibreOffice for DOCX to PDF | Free and runs on our server |
| Database | PostgreSQL | Stores chats and orders and prices |
| Order workflow | n8n (Webhook and AI and Google Sheets and Gmail nodes) | The team already runs an n8n server |
| Hosting | Docker containers on a cloud VPS with Nginx | Simple to deploy and restart |
| Deployment | Manual deployment with Docker Compose | Simple for the first release |

Agent function tools:

| Tool | What it does |
| --- | --- |
| `list_materials` | Returns the active materials and their sizes |
| `get_file_info` | Returns the file name and page count of an uploaded file |
| `offer_choices` | Shows answer buttons so the customer types less |
| `save_order_details` | Saves and checks each order detail that the customer gives |
| `calculate_estimate` | Works out the price from the price table. Used for both orders and price checks. |
| `show_order_summary` | Shows the summary card with the "Confirm order" and "Change" buttons |
| `get_order_status` | Returns the status of an order by order number and phone number |

No tool creates an order. Only the customer's click on "Confirm order" creates it (FR-019). The button calls the backend directly and not through the agent. So a prompt injection in the chat cannot place an order. Any change to a detail removes the old summary card. So an old card cannot be confirmed.

#### 3.9.5 How an order is placed

1. The customer opens the widget and uploads a document.
2. The backend stores the file and counts its pages.
3. The agent asks for the missing details one at a time.
4. The agent calls `calculate_estimate`. Then it calls `show_order_summary` to show the summary card.
5. The customer clicks "Confirm order".
6. The button calls the backend directly. The backend checks the details again. Then it saves the order and gives it an order number.
7. The backend sends the order to the n8n webhook.
8. n8n checks the order with an AI node. Then it records the order as a converted lead in the leads sheet.
9. n8n emails the printing team and the customer.
10. The widget shows the order number to the customer.

#### 3.9.6 Leads sheet: Google Sheets now and a CRM later

The first release records every lead and order in a Google Sheet. The printing team already works with spreadsheets. So they need no training and Cybergate pays no extra licence fee.

Google Sheets is a short-term choice. It has these limits for a growing order volume:

- It has no proper user roles or audit history for each order.
- Many staff editing the same sheet can overwrite each other.
- It cannot link repeat orders to one customer record.
- It has no built-in quotes or invoices or reports.

So a later release shall replace Google Sheets with a CRM or an order management system. The team will choose the system after the first release (Appendix F).

The design keeps this move simple:

- PostgreSQL stays the main store of every order. Google Sheets is only a copy for the printing team.
- Only the n8n workflow writes to the leads sheet (NFR-020A).
- The move replaces the Google Sheets node with the node or API of the new system. The chat agent and the backend do not change.
- The columns in FR-040A become the fields of the new system. Most CRM systems already have leads with a status. So unconverted and converted leads move across with no change in meaning.
- The team can import the old rows from the sheet.

## 4. Verification

### 4.1 Verification Methods

| Method | Meaning |
| --- | --- |
| Test | Use the system with set inputs and check the output. |
| Inspection | Read the code or the database or the server settings. |
| Analysis | Study logs or monitoring data over a period. |
| Demonstration | Show the feature working to the Tech Lead or the printing team. |

Appendix C gives the method for each requirement.

### 4.2 Verification Activities

Developer testing:

- Write unit tests for the price function and the page count.
- Test the backend API in Postman.
- Test the n8n workflow with pinned sample orders.
- Check Docker logs and n8n execution logs for errors during local runs.

QA:

- Write a test plan that follows ISO/IEC/IEEE 29119-3 (REF-04). IEEE 730 (REF-03) is for the QA plan and not for the test plan.
- Build a test set of 30 chats from the common order types of the printing team.
- Prepare test files: a 1-page PDF and a 48-page PDF and a 20 MB PDF and a DOCX file and a JPG. Add a renamed EXE file for the security test.
- Run every test case in section 4.3.
- Run regression tests after each bug fix.
- Run UAT with two members of the printing team and three test customers.
- Record results in a test report that follows ISO/IEC/IEEE 29119-3 (REF-04). Attach Docker logs and n8n execution logs and screenshots.

### 4.3 Test Cases

| ID | Test | Expected result |
| --- | --- | --- |
| TC-001 | Add the script tag to a test web page | The chat button shows at the bottom right corner. |
| TC-002 | Click the chat button | The popup opens with the greeting and three buttons. |
| TC-003 | Close the popup and open it again | The chat is still there. |
| TC-004 | Open the full order page URL | The same chat shows as a full page. |
| TC-005 | Open the widget on a phone | The chat opens in full screen. |
| TC-006 | Place a full order with buttons only | All details are asked. The summary card shows. |
| TC-007 | Type "20 copies in colour on A4" in one message | The agent saves all three details. It does not ask for them again. |
| TC-008 | Try to confirm before giving a phone number | The agent asks for the phone number first. |
| TC-009 | Click "Change" on the summary card and change the copies | The new summary shows the new copies and a new estimate. |
| TC-010 | Ask the agent about the weather | The agent says it can only help with printing orders. |
| TC-011 | Upload a 48-page PDF | The agent says the file has 48 pages. |
| TC-012 | Upload a JPG | The agent says the file has 1 page. |
| TC-013 | Upload a DOCX file | The page count matches the page count in Word. |
| TC-014 | Upload a 30 MB file and a ZIP file | Both are refused with a clear message. |
| TC-015 | Upload an EXE file renamed to PDF | The file is refused. |
| TC-016 | Ask for pages 40-60 of a 48-page file | The agent asks for a valid page range. |
| TC-017 | Order 10 pages and 3 copies in colour | Estimate is 30 × the colour price of that material. |
| TC-018 | Choose double-sided and spiral binding | The estimate adds both prices. |
| TC-019 | Change a price on the admin page and start a new order | The new estimate uses the new price. |
| TC-020 | Confirm an order | An order number shows. A converted lead row is added to the leads sheet. |
| TC-020A | Compare the new row with the order in PostgreSQL | Every column in FR-040A has the right value. |
| TC-021 | Check the team inbox and the customer inbox after TC-020 | Both emails arrive within 1 minute. The file link works. |
| TC-022 | Confirm an order for 500 copies of a 300-page document | The team email has an AI warning. |
| TC-023 | Turn off n8n and confirm an order | The order is saved. It reaches n8n after n8n starts again. |
| TC-024 | Break the Google Sheets credential and confirm an order | The Error Trigger branch emails the Tech Lead. |
| TC-025 | Check a status with a valid order number and phone number | The status shows. |
| TC-026 | Check a status with a wrong phone number | No order details show. |
| TC-027 | Change an order status to Ready | The customer gets an email. |
| TC-028 | Log in as staff and open an order | The details show. The file downloads. |
| TC-029 | Log in as staff and open the price page | Access is refused. Only the admin can edit prices. |
| TC-030 | Turn off a material | It no longer shows in the chat. |
| TC-031 | Use a wrong LLM API key and open the widget | The fallback form shows. An order from it reaches n8n. |
| TC-032 | Run the 30-chat test set | At least 28 chats collect all details correctly. |
| TC-033 | Send 20 messages and time the first words | 19 of 20 replies start within 3 seconds. |
| TC-034 | Measure the website load time with and without the widget | The widget adds at most 0.5 seconds. The script is under 100 KB. |
| TC-035 | Open the file link of an order without logging in after 8 days | Access is refused. |
| TC-036 | Send 40 messages in one minute | Messages after the 30th are refused. |
| TC-037 | Open the widget on all browsers in NFR-022 at 360px wide | No side scrolling. All features work. |
| TC-038 | Give a new customer the widget in UAT | A 10-page order is placed within 3 minutes. |
| TC-039 | Open the system with `http://` and check the browser network tab | Redirect to HTTPS. No API key in any response. |
| TC-040 | Tap "Check price" and ask for 10 pages and 2 copies in colour on 80 gsm bond paper | A breakdown shows with a total of 20 × the colour price. The agent asks for no file or contact details. |
| TC-041 | Upload a 48-page PDF during a price check | The breakdown uses 48 pages. |
| TC-042 | Tap "Place this order" after a price check | The order flow starts with the same details. The agent asks only for the missing details. |
| TC-043 | Use a wrong LLM API key and open the price calculator | The calculator still shows the correct cost. |
| TC-044 | Ask "How much more is colour than black and white?" | The agent shows both totals. |
| TC-045 | Check the orders table after a price check | No order is created. |
| TC-046 | Do a price check and open the leads sheet | A new row shows with the lead status "Unconverted" within 1 minute. |
| TC-047 | Do two price checks in the same chat | The sheet still has one row. It shows the second price. |
| TC-048 | Tap "Place this order" after TC-046 and confirm the order | The same row changes to "Converted". It shows the order number and the conversion date. No new row is added. |
| TC-049 | Place an order with no price check | A new row shows with the lead status "Converted". |
| TC-050 | Skip the contact question after a price check | The row is recorded with empty contact columns. |
| TC-051 | Give a name and phone number after a price check | The agent explains why it asks. The row shows the name and phone number. |
| TC-052 | Open the summary tab after TC-046 to TC-050 | The weekly counts and the conversion rate are correct. |

### 4.4 Acceptance Criteria

- All "Must" requirements pass QA.
- The agent collects all required details correctly in at least 28 of the 30 test chats.
- Every confirmed order shows in the leads sheet as a converted lead and reaches the printing team by email.
- Every price check shows in the leads sheet as an unconverted lead.
- No order is lost when n8n or the LLM API fails.
- The printing team completes UAT and signs off.

## 5. Appendices

### Appendix A: Assumptions and Dependencies

- The printing team gives the real materials list and price table in week 16.
- The printing team gives access to a Google Sheet for the leads sheet.
- Cybergate approves the Gemini API budget.
- The website team allows the widget script on cybergate.lk.
- The company n8n server and a cloud VPS are ready before week 17.
- Two printing team members are free for UAT in week 18.

### Appendix B: Glossary

See section 1.4.

### Appendix C: Traceability Matrix

Source codes:

- **MTG**: requirement meeting with the printing team in week 16 (REF-10)
- **UX**: UI/UX design notes in section 3.9.2
- **CH**: channel decision in section 3.9.1
- **RISK**: risk review in Appendix E

| Requirement | Source | Verification method | Test case |
| --- | --- | --- | --- |
| FR-001 | CH | Test | TC-001 |
| FR-002 | UX | Test | TC-001 |
| FR-003 | CH | Test | TC-002 |
| FR-004 | UX | Test | TC-003 |
| FR-005 | CH | Test | TC-004 |
| FR-006 | UX | Test | TC-005 |
| FR-007 | UX | Test | TC-002 |
| FR-008 | MTG | Test | TC-006 |
| FR-009 | MTG | Test | TC-006 |
| FR-010 | MTG | Test | TC-006 |
| FR-011 | MTG | Test | TC-006 |
| FR-012 | MTG | Test | TC-016 |
| FR-013 | MTG | Test | TC-008 |
| FR-014 | MTG | Test | TC-006 |
| FR-015 | UX | Test | TC-006 |
| FR-016 | UX | Test | TC-007 |
| FR-017 | RISK | Test | TC-008 |
| FR-018 | RISK | Test | TC-006 |
| FR-019 | RISK | Test | TC-020 |
| FR-020 | UX | Test | TC-009 |
| FR-021 | RISK | Test | TC-010 |
| FR-022 | MTG | Test | TC-018 |
| FR-023 | MTG | Test | TC-007 |
| FR-024 | MTG | Test | TC-018 |
| FR-025 | MTG | Demonstration | Shown in UAT |
| FR-026 | MTG | Test | TC-011 |
| FR-027 | RISK | Test | TC-014 |
| FR-028 | MTG | Test | TC-011 and TC-012 |
| FR-029 | RISK | Test | TC-011 |
| FR-030 | MTG | Test | TC-013 |
| FR-031 | RISK | Test | TC-016 |
| FR-032 | MTG | Demonstration | Shown in UAT |
| FR-033 | MTG | Test | TC-017 |
| FR-034 | MTG | Test | TC-019 |
| FR-035 | RISK | Inspection | Read the agent code and TC-017 logs |
| FR-036 | RISK | Test | TC-017 |
| FR-037 | MTG | Test | TC-018 |
| FR-038 | MTG | Test | TC-020 |
| FR-039 | RISK | Test | TC-023 |
| FR-040 | MTG | Test | TC-020 |
| FR-040A | MTG | Test | TC-020A |
| FR-041 | MTG | Test | TC-021 |
| FR-042 | MTG | Test | TC-021 |
| FR-043 | RISK | Test | TC-022 |
| FR-044 | RISK | Test | TC-024 |
| FR-045 | RISK | Test | TC-023 |
| FR-046 | MTG | Inspection | Read the team email in TC-021 |
| FR-047 | MTG | Test | TC-025 |
| FR-048 | MTG | Inspection | Check the orders table |
| FR-049 | MTG | Test | TC-027 |
| FR-050 | MTG | Test | TC-028 |
| FR-051 | MTG | Test | TC-028 |
| FR-052 | MTG | Test | TC-028 |
| FR-053 | MTG | Test | TC-027 |
| FR-054 | MTG | Test | TC-030 |
| FR-055 | MTG | Test | TC-019 |
| FR-056 | MTG | Test | TC-029 |
| FR-057 | UX | Demonstration | Shown in UAT |
| FR-058 | MTG | Demonstration | Shown in UAT |
| FR-059 | RISK | Inspection | Check the usage_costs table |
| FR-060 | RISK | Test | TC-031 |
| FR-061 | RISK | Test | TC-031 |
| FR-062 | MTG | Test | TC-040 and TC-045 |
| FR-063 | UX | Test | TC-040 |
| FR-064 | MTG | Test | TC-040 |
| FR-065 | RISK | Test | TC-040 |
| FR-066 | RISK | Inspection | Read the backend code and compare TC-040 with TC-017 |
| FR-067 | UX | Test | TC-041 |
| FR-068 | UX | Test | TC-042 |
| FR-069 | RISK | Test | TC-043 |
| FR-070 | UX | Test | TC-044 |
| FR-071 | MTG | Test | TC-046 |
| FR-072 | MTG | Test | TC-046 |
| FR-073 | RISK | Test | TC-047 |
| FR-074 | MTG | Test | TC-048 |
| FR-075 | MTG | Test | TC-049 |
| FR-076 | MTG | Test | TC-048 |
| FR-077 | MTG | Test | TC-051 |
| FR-078 | RISK | Test | TC-051 |
| FR-079 | RISK | Test | TC-050 |
| FR-080 | MTG | Test | TC-052 |
| NFR-001 | UX | Test | TC-037 |
| NFR-002 | UX | Demonstration | TC-038 |
| NFR-003 | UX | Inspection | Read the chats from TC-032 |
| NFR-004 | UX | Test | TC-001 |
| NFR-005 | RISK | Test | TC-033 |
| NFR-006 | RISK | Test | TC-034 |
| NFR-007 | MTG | Test | TC-011 |
| NFR-008 | MTG | Test | TC-021 |
| NFR-009 | MTG | Test | TC-032 |
| NFR-010 | RISK | Test | TC-031 |
| NFR-011 | RISK | Test | TC-023 |
| NFR-012 | MTG | Inspection | Backup check in the release checklist |
| NFR-013 | CH | Test | TC-039 |
| NFR-014 | RISK | Test | TC-035 |
| NFR-015 | CH | Test | TC-039 |
| NFR-016 | RISK | Test | TC-015 |
| NFR-017 | RISK | Test | TC-036 |
| NFR-018 | CH | Inspection | Check the staff table |
| NFR-019 | RISK | Inspection | Read the server logs after TC-032 |
| NFR-020 | MTG | Test | TC-019 and TC-030 |
| NFR-020A | MTG | Inspection | Read the backend code. Only n8n has the Google Sheets credential. |
| NFR-021 | MTG | Demonstration | Start the system on a fresh test server |
| NFR-022 | MTG | Test | TC-037 |
| NFR-023 | MTG | Demonstration | Add the widget to a test page of the website |
| NFR-024 | MTG | Test | Send a test order and check the n8n execution |
| NFR-025 | MTG | Demonstration | Import the JSON into a test n8n server |

### Appendix D: Project Plan

#### Timeline

The project follows the seven SDLC stages. Weeks 16-18 have no weekday public holidays. Binara Full Moon Poya Day (26-09-2026) falls on a Saturday. So the project has 15 working days. Each stage gets at least one day. Saturday and Sunday are weekly holidays as per the company working schedule.

| Week | Day | Date | Stage | Main work |
| --- | --- | --- | --- | --- |
| 16 | Monday | 14-09-2026 | 1. Planning and requirements | Requirement meeting with the printing team. Collect sample orders and the current order spreadsheet. |
| 16 | Tuesday | 15-09-2026 | 1. Planning and requirements | Write this document. Channel decision. Get the materials list and price table. |
| 16 | Wednesday | 16-09-2026 | 2. UI/UX design | User flows for a new order and a status check and the fallback form. Wireframes. |
| 16 | Thursday | 17-09-2026 | 2. UI/UX design | Figma mockups of the widget and the summary card and the admin pages. Review with the printing team. |
| 16 | Friday | 18-09-2026 | 3. System design | Architecture and database design. Agent tools. n8n node plan. |
| 17 | Monday | 21-09-2026 | 4. Development | Backend set up. Upload API with page count. Price table and estimate function for orders and price checks. |
| 17 | Tuesday | 22-09-2026 | 4. Development | LangGraph order agent with Gemini and the function tools. |
| 17 | Wednesday | 23-09-2026 | 4. Development | Chat widget and the embed script. Order page with the price calculator. Admin pages. |
| 17 | Thursday | 24-09-2026 | 4. Development | n8n lead and order recording workflow with the AI check and Google Sheets and Gmail. An Error Trigger branch in the same workflow. |
| 17 | Friday | 25-09-2026 | 5. Developer testing | Unit tests. Postman tests. n8n tests with pinned data. Fix bugs from Docker logs. |
| 18 | Monday | 28-09-2026 | 6. QA | Test plan and test cases. Prepare test files and the 30-chat test set. |
| 18 | Tuesday | 29-09-2026 | 6. QA | Run the functional and security test cases. Log bugs in GitLab. |
| 18 | Wednesday | 30-09-2026 | 6. QA | Bug fixes with the team. Regression tests. |
| 18 | Thursday | 01-10-2026 | 6. QA (UAT) | UAT with the printing team and test customers. Write the test report. |
| 18 | Friday | 02-10-2026 | 7. Deployment and maintenance | Manual deployment on the VPS. Add the widget to the website. Turn on monitoring. |

#### Deployment and maintenance

- Deploy the system with Docker on a cloud VPS.
- Use a subdomain with an HTTPS certificate.
- Deploy by hand. Pull the release tag from GitLab on the server and run Docker Compose.
- Import the n8n workflow into the company n8n server. Add the Google Sheets and Gmail credentials there.
- Add the widget script tag to the Cybergate website.
- Place a test order after each deployment.
- Name branches and tags with the Cybergate naming rules.
- Check the n8n execution list and the LLM cost each day.
- Back up the database and the uploaded files each day.
- Fix issues from the printing team and customers after release.

### Appendix E: Risks

| ID | Risk | Effect | Plan |
| --- | --- | --- | --- |
| R-01 | The LLM gives a wrong price | The customer expects a lower price | The price comes only from the price function tool (FR-035). Price checks use the same function (FR-066). The estimate note says the team confirms the final price (FR-036). |
| R-02 | The agent creates an order with missing details | The team must call the customer | Check all required fields before the summary (FR-017). Create the order only after confirmation (FR-019). |
| R-03 | The page count is wrong | The estimate is wrong | Ask the customer to confirm the page count (FR-029). Test with real files (TC-011 to TC-013). |
| R-04 | n8n is down | The team does not see the order | Save the order in PostgreSQL first (FR-039). Retry the webhook (FR-045). |
| R-05 | A customer uploads a harmful file | Server or staff computers get infected | Check the real file type (NFR-016). Keep files private (NFR-014). |
| R-06 | The LLM API fails | Customers cannot order | Show the fallback form (FR-060). |
| R-07 | LLM cost grows | Monthly cost goes over budget | Use Gemini Flash-Lite. Keep replies short (NFR-003). Track cost each day (FR-059). |
| R-08 | The order volume outgrows Google Sheets | Staff overwrite rows and lose track of orders | Keep PostgreSQL as the main store. Plan the move to a CRM or an order management system (section 3.9.6). |
| R-09 | Customers do not want to share contact details for a price check | Fewer leads to follow up | Make contact details optional (FR-077). Explain why the agent asks (FR-078). |

### Appendix F: Open Questions

- What is the real materials list and price table of the printing team?
- Does the team need a minimum order amount?
- Should the team call unconverted leads that left contact details? After how many days?
- Should the first release take online payments through a payment gateway?
- Which subdomain will host the order page?
- Should the widget show on every page of cybergate.lk or only on the solutions page?
- Does the team want Sinhala and Tamil replies in a later release?
- Which CRM or order management system should replace Google Sheets? When should the move happen?
