# Security Issues in Chat AI Agents

A reading guide for interns. Each section explains one risk in simple terms and links to the main sources.

Chat AI agents read text from users, documents, websites and tools. Many of them can also take actions. This creates a large attack surface.

---

## 1. Direct prompt injection and jailbreaks

- **Ranked number one by OWASP:** Prompt injection has been at the top of the OWASP LLM list since the list started in 2023.
- **What it is:** A user writes a prompt that changes the bot's behavior, for example to reveal information they should not see.
- **Automated jailbreaks (Zou et al., CMU):** Researchers built an automatic method that finds strange character strings. When added to a request, these strings make the model ignore its safety rules. The strings also worked on other, closed models. The authors say it is unclear if this can ever be fully fixed.
- **Many-shot jailbreaking (Anthropic, NeurIPS 2024):** The attacker fills one long prompt with hundreds of fake dialogues where an "assistant" answers harmful questions. This can override safety training. It became possible because of larger context windows.

**References**
- [OWASP Top 10 for LLM Applications (GenAI Security Project)](https://genai.owasp.org/)
- [CSO Online: 10 most critical LLM vulnerabilities](https://www.csoonline.com/article/575497/owasp-lists-10-most-critical-large-language-model-vulnerabilities.html)
- [HackerOne: OWASP Top 10 for LLMs 2025](https://www.hackerone.com/blog/owasp-top-10-llms-2025-how-genai-risks-are-evolving)
- [Paper: Universal and Transferable Adversarial Attacks on Aligned Language Models (arXiv 2307.15043)](https://arxiv.org/abs/2307.15043)
- [CMU: LLM Attacks project page](https://www.cmu.edu/flame/research/2024/llm-attacks.html)
- [Anthropic: Many-shot jailbreaking](https://www.anthropic.com/research/many-shot-jailbreaking)
- [Paper: Many-shot Jailbreaking, NeurIPS 2024](https://proceedings.neurips.cc/paper_files/paper/2024/hash/ea456e232efb72d261715e33ce25f208-Abstract.html)

---

## 2. Indirect prompt injection (hidden in documents, websites, emails)

- **The key paper (Greshake et al., AISec@CCS 2023):** When an LLM reads outside content, the line between data and instructions disappears. Attackers can hide prompts in content the agent will read later.
- **Real systems were affected:** The authors attacked Bing Chat (GPT-4) and code-completion tools. They showed that a hidden prompt can act like running code: it can change what the app does and which APIs it calls.
- **Typical example:** A user asks the bot to summarize a web page. The page contains hidden text telling the bot to read private data and leak it.

**References**
- [Paper: Not what you've signed up for, indirect prompt injection (arXiv 2302.12173)](https://arxiv.org/abs/2302.12173)
- [GitHub: greshake/llm-security (demos)](https://github.com/greshake/llm-security)
- [CISPA publication page](https://cispa.de/en/research/publications/77133-not-what-you-ve-signed-up-for-compromising-real-world-llm-integrated-applications-with-indirect-prompt-injection)

---

## 3. Data exfiltration through the chat interface

- **Markdown image attack:** A hidden prompt tells the bot to show an image whose URL contains private data. When the chat app loads the image, the data goes to the attacker's server.
- **A repeated pattern:** This bug has been found in ChatGPT, Google Bard, Writer.com, Amazon Q, Google NotebookLM, GitHub Copilot Chat and others.
- **The rule to remember:** If a chat app sees both private data and untrusted content, and it renders images or links, it is at risk.
- **Still happening:** New cases were reported in 2026.

**References**
- [Simon Willison: Exfiltration attacks (tag page)](https://simonwillison.net/tags/exfiltration-attacks)
- [Simon Willison: GitHub Copilot Chat, prompt injection to data exfiltration](https://simonwillison.net/2024/Jun/16/github-copilot-chat-prompt-injection/)
- [Paper: Exfiltration of personal information from ChatGPT via prompt injection (arXiv 2406.00199)](https://arxiv.org/pdf/2406.00199)
- [Paper: Prompt injection in real-world production systems (arXiv 2412.06090)](https://arxiv.org/pdf/2412.06090)

---

## 4. Memory poisoning (persistent attacks)

- **SpAIware (Johann Rehberger, 2024):** A hidden prompt in a web page or document wrote fake instructions into ChatGPT's long-term memory.
- **Impact:** In the proof of concept, every future conversation was sent to the attacker's server, even in new chats.
- **Status:** OpenAI released a partial fix. The researcher advises users to review stored memories regularly.

**References**
- [The Hacker News: ChatGPT macOS flaw and SpAIware](https://thehackernews.com/2024/09/chatgpt-macos-flaw-couldve-enabled-long.html)
- [Schneier on Security: Planting false memories in ChatGPT](https://www.schneier.com/blog/archives/2024/10/hacking-chatgpt-by-planting-false-memories-into-its-data.html)
- [TechRadar: False memories used to steal data](https://www.techradar.com/pro/hacker-creates-false-memories-in-chatgpt-to-steal-victim-data-but-it-might-not-be-as-bad-as-it-sounds)

---

## 5. Sensitive information disclosure and system prompt leakage

- **OWASP LLM02:** Prompt injection and sensitive information disclosure are the two most severe LLM threats.
- **System prompt leakage:** Added to the OWASP list in 2025. Rules written in a system prompt can be bypassed, so never put secrets there.
- **Training data extraction (Nasr, Carlini et al., ICLR 2025):** Researchers extracted gigabytes of training data from open models and from ChatGPT. One simple trick was asking ChatGPT to repeat one word forever. The paper shows that alignment does not remove memorized data.

**References**
- [Trend Micro: OWASP Top 10 risks for LLMs](https://www.trendmicro.com/en/what-is/ai/owasp-top-10.html)
- [Barracuda: OWASP Top 10 for LLMs, 2025 updates](https://blog.barracuda.com/2024/11/20/owasp-top-10-risks-large-language-models-2025-updates)
- [Paper: Scalable Extraction of Training Data from (Production) Language Models (arXiv 2311.17035)](https://arxiv.org/abs/2311.17035)
- [ICLR 2025 paper page](https://proceedings.iclr.cc/paper_files/paper/2025/hash/cce0e917b050208170151f77b497fc71-Abstract-Conference.html)

---

## 6. Excessive agency and tool misuse

- **Growing risk:** OWASP warns about "excessive agency", where an agent takes actions outside what it should be allowed to do.
- **OWASP Top 10 for Agentic Applications 2026:**
  - ASI01 Agent Goal Hijack: bad content changes the agent's goal.
  - ASI02 Tool Misuse and Exploitation: the agent uses real tools in unsafe ways. Example: an invoice agent is tricked into emailing private documents to an outsider.
  - ASI03 Identity and Privilege Abuse: the agent leaks or misuses its access.
  - ASI09 Human-Agent Trust Exploitation: people trust the agent too much.
- **Chain reactions:** One problem can lead to another: goal hijack, then tool misuse, then cascading failures, then human over-trust.

**References**
- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/2025-12-09/owasp-top-10-for-agentic-applications-for-2026)
- [Palo Alto Networks: Why the OWASP Agentic Top 10 matters](https://www.paloaltonetworks.com/blog/?p=349925)
- [TechRepublic: OWASP drops first AI agent risk list](https://www.techrepublic.com/article/news-owasp-ai-agent-risk-list/)

---

## 7. Wrong answers and legal liability

- **Moffatt v. Air Canada (2024):** The airline's chatbot gave wrong information about bereavement fares. A Canadian tribunal held Air Canada liable and ordered it to pay damages.
- **The tribunal's view:** A chatbot is part of the company's website, so the company is responsible for what it says.
- **The lesson:** Wrong answers about prices, refunds or policies are a business and legal risk, not only a quality problem.

**References**
- [American Bar Association: Companies remain liable for AI chatbot information](https://www.americanbar.org/groups/business_law/resources/business-law-today/2024-february/bc-tribunal-confirms-companies-remain-liable-information-provided-ai-chatbot/)
- [CBC News: Air Canada found liable for chatbot's bad advice](https://www.cbc.ca/amp/1.7116416)
- [Pinsent Masons: Air Canada case highlights AI liability risks](https://www.pinsentmasons.com/en-gb/out-law/news/air-canada-chatbot-case-highlights-ai-liability-risks)

---

## 8. Supply chain and data poisoning

- **OWASP 2025:** Lists Supply Chain Vulnerabilities (LLM03) and Data and Model Poisoning (LLM04). Risks include unsafe models, plugins and training data.
- **NIST AI 100-2e2025:** The official US taxonomy of attacks on AI. For generative AI it covers evasion, poisoning, privacy and misuse attacks. The 2025 version adds more on supply chain attacks and agent security.

**References**
- [NIST AI 100-2e2025: Adversarial Machine Learning taxonomy](https://csrc.nist.gov/pubs/ai/100/2/e2025/final)
- [NIST AI 100-2e2025 PDF](https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-2e2025.pdf)
- [SC World: NIST releases new AI attack taxonomy](https://www.scworld.com/news/nist-releases-new-ai-attack-taxonomy-with-expanded-genai-section)
- [Cisco: Co-authoring the NIST taxonomy update](https://blogs.cisco.com/security/cisco-co-authors-update-to-nist-adversarial-machine-learning-taxonomy)

---

## Main defenses

- Keep credentials and real actions in application code, not in the model. Give least privilege for each operation.
- Add a human approval step for sensitive actions.
- Filter inputs and mask confidential data.
- Block automatic loading of images and links to unknown domains, to stop Markdown exfiltration.
- Let users review and delete what the agent remembers.
- Check what the bot says about prices and policies, and red team before launch.

---

## Where to start reading

1. [OWASP Top 10 for LLM Applications](https://genai.owasp.org/) and the [OWASP Agentic Top 10 2026](https://genai.owasp.org/resource/2025-12-09/owasp-top-10-for-agentic-applications-for-2026): the standard risk lists.
2. [NIST AI 100-2e2025](https://csrc.nist.gov/pubs/ai/100/2/e2025/final): the official attack taxonomy.
3. [Greshake et al. (arXiv 2302.12173)](https://arxiv.org/abs/2302.12173): the classic paper on indirect prompt injection.
4. [Zou et al. (arXiv 2307.15043)](https://arxiv.org/abs/2307.15043): the classic paper on automated jailbreaks.
5. [Simon Willison's exfiltration tag](https://simonwillison.net/tags/exfiltration-attacks): many real-world examples.
