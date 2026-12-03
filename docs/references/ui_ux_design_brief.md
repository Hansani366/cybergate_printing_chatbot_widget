# Cybergate Printing Order Chatbot: UI/UX Design

- **Weeks:** 16-18 (design on Thursday 17-09-2026)
- **Source:** `projects/chat/cybergate_printing_order_chatbot/cybergate_printing_order_chatbot_requirements.md` (sections 3.2 and 3.3 and 3.9.2 and 3.9.3)
- **Device:** A chat widget on the Cybergate website (laptop and phone). A full order page. Admin pages on a laptop.

## Users

| User | What they do |
| --- | --- |
| Customer | Checks a price or places a printing order or checks an order status |
| Printing staff | Handle orders and change the order status |
| Admin | Manages materials and prices and staff accounts |

## Screens to design

| Screen | Purpose | Priority | Screenshot |
| --- | --- | --- | --- |
| Chat button | Opens the widget from any website page | Must | 27 |
| Chat popup | Guided order chat with buttons and file upload | Must | 20 and 23 and 27 |
| Order summary card | All details and the estimate. "Confirm order" and "Change" buttons. | Must | 20 |
| Price check card | The price breakdown and the estimate note. "Place this order" button. | Must | 20 |
| Order confirmed message | The order number and the next steps | Must | |
| Order status | The customer enters the order number and the phone number | Must | |
| Fallback order form | Same fields as the chat for when the LLM fails | Must | |
| Full order page with price calculator | The same chat as a full page. A calculator that works without the LLM. | Should | |
| Admin: orders | List and details. Status change and file download. | Must | |
| Admin: materials and prices | Edit the materials list and the price table | Must | |
| Admin: staff | Create and disable staff accounts | Must | |

## Design requirements

**Widget**

- A round chat button at the bottom right corner of the page. (FR-002)
- The popup is about 380px wide and 600px tall on a laptop. On a phone it opens in full screen. (FR-006)
- Use the Cybergate brand colours in the widget header and the chat button.
- The first message greets the customer. It shows three buttons: "Place an order" and "Check price" and "Check my order". (FR-007)
- Show quick reply buttons for the material and colour options. The customer may also type. (FR-015)
- After each upload show a small card with the file name and the page count.
- Show a typing indicator while the agent writes.
- The agent asks one question at a time. Each reply is at most three short sentences. (NFR-003)
- The widget does not block the website content when it is closed. (NFR-004)

**Cards**

- Order summary card: material and size and colour and sides and pages and copies and binding and delivery and the estimate in LKR. Add the note "Final price is confirmed by the printing team". (FR-036)
- Price check card: price per page and pages and copies and extras and the total in LKR. Add the note "This is an estimate. Final price is confirmed by the printing team". Add a "Place this order" button. (FR-064 and FR-065 and FR-068)
- Before the agent saves contact details it says why it asks for them. The customer can skip. (FR-077 and FR-078)

**Admin**

- Orders list with the newest first and filters by status and date. (FR-051 and FR-057)
- Order statuses: Received and Printing and Ready and Completed and Cancelled. (FR-048)
- Order numbers look like `CP-2026-0001`. (FR-038)

**General**

- The widget and the order page work from 360px wide with no side scrolling. (NFR-001)
- A new customer places a 10-page order within 3 minutes without help. (NFR-002)

## Sample content

Example chat from the SRS:

> **Agent:** Hi! I can help you place a printing order. Please upload the document you want to print.
>
> **Customer:** *(uploads `thesis.pdf`)*
>
> **Agent:** Thanks. Your file has 48 pages. Do you want to print all pages or only some?
>
> **Customer:** All pages. 3 copies in black and white.
>
> **Agent:** Got it. Which paper would you like? *(buttons for each active material)*

- Materials: 80 gsm bond paper and 100 gsm bond paper. Glossy art paper and matte art paper. Art board. Sticker paper.
- Paper sizes: A4 and A3 and A5.
- Binding: none or stapling or spiral binding.
- Delivery: pickup or delivery to an address.
- Use sample prices only.

## Prompt

```text
Design high fidelity UI mockups for a printing order chatbot.
It is a chat widget on the website of a printing service called "Cybergate Printing".
A chat AI agent helps customers check a price or place a printing order or check an order status.

Output:
- One HTML file that uses Tailwind CSS from the CDN.
- Show each screen in its own frame with a small label above it like a Figma frame.
- Put the brand colours in CSS variables at the top of the file. Use a placeholder brand colour for now.
- Use a grey box with the word "Logo" in place of a real logo.

Widget rules:
- A round chat button at the bottom right corner.
- The popup is 380 x 600 on a laptop. On a phone it opens in full screen.
- The brand colour is used in the widget header and the chat button.
- The agent asks one question at a time. Each reply is at most three short sentences.
- Show quick reply buttons so the customer types less.
- Show a typing indicator while the agent writes.

Screens:
1. Laptop frame 1440 x 900. A simple printing service home page with the round chat button. The widget is closed.
2. Laptop frame 1440 x 900. The same page with the widget open on the greeting. The greeting shows three buttons: "Place an order" and "Check price" and "Check my order".
3. Widget frame 380 x 600. The order chat:
   - Agent: "Hi! I can help you place a printing order. Please upload the document you want to print."
   - The customer uploads thesis.pdf. Show a small file card with the name and "48 pages".
   - Agent: "Thanks. Your file has 48 pages. Do you want to print all pages or only some?"
   - Customer: "All pages. 3 copies in black and white."
   - Agent: "Got it. Which paper would you like?" with buttons for 80 gsm bond and 100 gsm bond and glossy art paper.
4. Widget frame 380 x 600. The order summary card. It shows material and size and colour and sides and pages and copies and binding and pickup or delivery. It shows the estimate in LKR. Add the note "Final price is confirmed by the printing team". Add "Confirm order" and "Change" buttons.
5. Widget frame 380 x 600. The price check card. It shows price per page and pages and copies and extras and the total in LKR. Add the note "This is an estimate. Final price is confirmed by the printing team". Add a "Place this order" button.
6. Widget frame 380 x 600. The order confirmed message with the order number CP-2026-0001 and the next steps.
7. Widget frame 380 x 600. The order status check. The customer enters the order number and the phone number. Show the status "Printing".
8. Widget frame 380 x 600. The fallback order form with the same fields as the chat. Show a short message that the chat is not available now.
9. Phone frame 390 x 844. The widget in full screen on a phone.
10. Laptop frame 1440 x 900. The full order page with the chat on the left and a price calculator form on the right.
11. Laptop frame 1440 x 900. Admin orders list. Newest first. Filters by status and date. Status badges for Received and Printing and Ready and Completed and Cancelled.
12. Laptop frame 1440 x 900. Admin order details with the file download and the status change and the chat of the order.
13. Laptop frame 1440 x 900. Admin materials and prices table. Each material has a price per page for colour and for black and white. Each row has an on and off switch.
14. Laptop frame 1440 x 900. Admin staff accounts with create and disable buttons.

Use sample data only. Do not use real names or real phone numbers or real prices.
Every screen must work from 360px wide without side scrolling.
```

## Checklist

- [ ] The chat button is round and at the bottom right.
- [ ] The greeting has the three buttons.
- [ ] The file card shows the page count.
- [ ] The summary card has "Confirm order" and "Change".
- [ ] The price check card has the estimate note and "Place this order".
- [ ] The order number looks like `CP-2026-0001`.
- [ ] The fallback form exists.
