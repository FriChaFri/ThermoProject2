# WS10 Presentation Planning Worksheet

**Name:** Charles Friley  
**Course:** ME 401  
**Date:** April 17, 2026  

## Project Overview

### 1. Required Project: Energy System Design: Individual

**Title / System Type:**  
Power System Optimization for Port Electrification: Port of Aqaba, Jordan

**Goal / Design Objective:**  
The goal of this project was to evaluate an energy system for port electrification in Aqaba, Jordan. The project focused on whether a renewable-first system could be improved by adding concentrated solar power (CSP) and thermal storage to reduce unmet demand and improve reliability.

**Key Methods / Tools Used:**  
I used Python modeling, hourly energy data, solar/wind/demand datasets, and dispatch logic for CSP plus thermal storage. I also used AI tools to organize course materials, interpret assignment requirements, help build and debug scripts, and turn the results into a professional report. A major part of the process was experimenting with giving the AI access to the same information I had: class transcripts, assignment instructions, announcements, data files, and supporting documents.

**Main Findings / Results:**  
The renewable-only baseline left a significant amount of unmet energy. The tuned CSP plus thermal storage case reduced unmet energy from about 57.57 MWh to 38.52 MWh, which was a 33.10% reduction. The hourly reliability metric improved from 51.11% to 59.43%. The project showed that CSP plus thermal storage helped, but it also showed that a more complete design would need cost, siting, and multi-year weather analysis before a final procurement recommendation.

**Big Takeaway:**  
My biggest takeaway was not only about CSP or port electrification. It was about learning how to use AI as an engineering assistant. I learned that I know enough thermodynamics and energy systems to direct an AI model, check whether its work makes sense, and produce useful engineering work. I also learned that giving an AI too much raw context without a strong organization system can create problems like context overload, weaker retrieval, and more hand-holding.

### 2. Elective Project: Individual

**Selected Project:** Engine Cycles

**Title / Focus:**  
Ideal-Cycle Screening of Otto, Diesel, Brayton, and Rankine Systems for a Cargo/Delivery Drone Application

**Goal / Research Question:**  
The goal is to compare four common thermodynamic cycles, Otto, Diesel, Brayton, and Rankine, for a cargo/delivery drone. The main research question is: which cycle gives the best overall fit when ideal thermodynamic performance is compared with practical drone constraints like packaging, weight, scale, heat rejection, and system complexity?

**Key Methods / Tools Used:**  
The project uses ideal-cycle thermodynamic models, Python calculations, cycle diagrams, sensitivity sweeps, and a practical screening matrix. The comparison includes thermal efficiency, net specific work, heat input, and a simple mission proxy for a 25 kW drone case. For the workflow, I also built a more organized AI-managed repository than I had in Project 1. Instead of manually organizing every file myself, I provided new course materials and project inputs in a controlled way, then used the AI agent to sort them into the right locations, update documentation, maintain deliverables, and keep the project traceable. I also experimented with embedding-based search so the AI could retrieve only the most relevant context instead of loading everything at once.

**Main Findings / Results:**  
The preliminary analysis shows that Diesel has the strongest pure thermodynamic performance, with the highest ideal efficiency and the best mission-proxy range. Otto is close behind thermodynamically and appears to be the best balanced choice once small-engine maturity, packaging, and drone integration are considered. Brayton and Rankine are useful comparisons, but they are less practical for this drone-scale application because of efficiency, thermal-management, and system-complexity concerns.

**Big Takeaway:**  
This project taught me that engineering selection is not just about choosing the highest efficiency number. The best answer depends on how the model connects to the real system. It also taught me that AI can be much more effective when the repository, search system, and agent workflow are designed intentionally. Compared with Project 1, Project 2 felt more like managing a small AI engineering team: I reviewed work, gave direction, checked assumptions, and guided the final recommendation rather than manually writing every line of code or text myself.

## Integration & Reflection: Individual

**Connections:**  
Both projects are about energy conversion and system-level decision-making. Project 1 looked at a port electrification system where renewable generation, storage, and reliability had to be balanced. Project 2 looks at thermodynamic cycles where ideal efficiency, power output, and practical platform constraints have to be balanced. In both cases, the important engineering task is not only running calculations. It is deciding what assumptions matter, comparing alternatives fairly, and making a recommendation while being honest about limitations.

The projects also connect through my AI workflow. In Project 1, I experimented with giving the AI a large amount of course and project context directly. That helped, but it also exposed problems: too much context could become noisy, the repository was not organized enough, and working with the example project scripts was harder than expected. In Project 2, I tried to improve that process by building a more AI-maintained repo and using embedding-based search to pull in only the context needed for a specific task.

**Skills & Tools:**  
Across both projects, I developed skills in Python modeling, data organization, technical writing, thermodynamic interpretation, repository management, and AI-assisted engineering. I also practiced prompt design, AI review, traceability, and using search/retrieval systems to manage a large body of course materials.

One of the biggest technical experiments in Project 2 was comparing retrieval approaches. I tried local Nvidia Nemotron embeddings, but they were difficult to run reliably on my computer. I then used OpenAI and Gemini embeddings through APIs. OpenAI embeddings were cheaper and worked well for text, so I used them for routine search. Gemini embeddings were multimodal and could process videos more directly, so they were useful when I wanted to search lecture videos or other media. That helped reduce context overload because the AI could search the repository instead of loading every document and transcript into the conversation.

**Challenges & Insights:**  
The biggest challenge was learning how much control to give the AI. In Project 1, I sometimes gave the AI too much context at once and had to work around context rot, messy organization, and unclear handoffs. In Project 2, I learned that the AI worked better when the repo had clear rules, stable folders, a knowledge index, and a workflow where I mostly reviewed and directed instead of manually managing every file.

The tradeoff is that I may not learn as much about every specific thermodynamics detail as I would if I did everything by hand. I think that tradeoff is acceptable for this class project because the skill I am practicing is different: can I manage AI agents well enough to solve real engineering problems, check their work, and communicate the results responsibly? I still need enough thermodynamics knowledge to recognize bad assumptions, ask better questions, and verify the conclusions.

**Future Work:**  
If I had more time, I would extend Project 2 by making the drone model more realistic. I would add propeller efficiency, engine mass, fuel storage, emissions, noise, cooling requirements, and uncertainty bands. That would make the Otto versus Diesel comparison more meaningful because the current result is a screening study, not a full propulsion design.

I would also keep improving the AI workflow itself. The next version would compare retrieval quality more systematically, document when OpenAI text embeddings are enough, and define when a more expensive multimodal Gemini search is worth using. That would make the AI-agent workflow more reliable for future engineering projects.

## 5-Minute Pitch Planning: Individual

The presentation should focus on Project 2 while briefly connecting it to Project 1 and the semester-long AI-assisted engineering workflow.

| Slide Title | Key Points | Visuals | Time |
|---|---|---|---|
| 1. Project Question | Introduce the cargo/delivery drone application. State the comparison question: which cycle is the best fit when thermodynamics and practical constraints are both considered? | Simple title slide or small drone/system image | 0:30 |
| 2. Why Cycle Choice Matters | Explain that a drone needs efficiency, power density, low weight, manageable heat rejection, and a practical package. Set up why the highest efficiency cycle may not automatically be the best system choice. | Simple block diagram showing drone requirements leading to cycle selection | 0:40 |
| 3. Methods / Comparison Setup | Explain the four cycles compared: Otto, Diesel, Brayton, and Rankine. Mention ideal-cycle models, Python calculations, T-s/P-v diagrams, sensitivity sweeps, and practical scoring. | Cycle diagram set or workflow diagram | 0:55 |
| 4. Results / Short List | Show that Diesel leads in pure efficiency and range, while Otto is close and better from an integration perspective. Explain why Brayton and Rankine fall away for this scale. | Efficiency/range comparison plot or baseline summary chart | 1:05 |
| 5. Recommendation | Present Otto as the best balanced screening recommendation, with Diesel as the main endurance-focused alternative. Emphasize that this is a conditional engineering recommendation, not a universal answer. | Final score or tradeoff matrix | 0:55 |
| 6. Reflection Across Both Projects | Connect Project 2 back to Project 1. Discuss how both projects required assumptions, modeling, comparison, and recommendation. Highlight the AI-workflow lesson: Project 1 exposed context/organization problems, and Project 2 used a more automated repo plus embedding search to reduce them. | Small comparison table: Project 1 workflow vs. Project 2 workflow | 0:45 |
| 7. Closing Takeaway | End with the main semester takeaway: I can use thermodynamics knowledge to direct AI tools, evaluate results, and manage an AI-assisted engineering workflow. | One-sentence takeaway slide | 0:10 |

## Closing Thought

Through these projects, I learned that modern engineering work is not only about personally doing every calculation by hand. It is also about knowing enough physics to ask good questions, direct the tools, check assumptions, and judge whether the output makes sense. My biggest semester takeaway is that I can manage AI agents as part of an engineering workflow, but the quality of the result still depends on my ability to organize context, review the work, and take responsibility for the final recommendation.
