# AI Showcase Brief for ME 401 Projects

## Purpose

This brief prepares a short class showcase on how AI was used across Thermo Project 1 and Thermo Project 2. The strongest story is the contrast:

- Project 1 used AI heavily as a coding, writing, debugging, and organization copilot.
- Project 2 changed the workflow itself by making the repository AI-maintained, searchable, and traceable.

## Project 1: What Happened

Project 1 was a renewable energy infrastructure optimization project for port electrification at Aqaba, Jordan. The engineering question became: can a renewable-first port energy system be improved by adding concentrated solar power and thermal storage?

Main technical work:

- Chose Aqaba after AI-supported brainstorming across candidate port locations.
- Gathered and organized solar, wind, demand, temperature, and DNI-related data.
- Used Python to model hourly solar/wind supply, demand, CSP output, storage dispatch, unmet demand, and reliability.
- Built a final tuned CSP plus thermal storage case.
- Produced final report material in LaTeX with figures, tables, and reproducibility notes.

Main result:

- Baseline unmet energy: about 57.57 MWh.
- Tuned CSP plus storage unmet energy: about 38.52 MWh.
- Unmet-energy reduction: about 33.10%.
- Hourly reliability improved from 51.11% to 59.43%.

How AI helped:

- Brainstormed initial port locations and renewable technology options.
- Read assignment prompts and class context to clarify what each workshop needed.
- Helped organize transcripts, clarifications, data, report drafts, and AI-use memos.
- Helped build and refine the WS5 Python analysis script.
- Helped add validation checks for sign conventions, storage bounds, dispatch balance, and physical plausibility.
- Helped draft LaTeX reports and AI-use documentation.

Project 1 limitation / lesson:

- The workflow was useful but messy. A lot of context was pushed directly into the AI, and the repo organization was more manual.
- The reflection notes say the AI sometimes did too much, especially in data processing and analysis, which saved time but reduced depth of learning.
- The big lesson was that AI is powerful only when the human keeps ownership of assumptions, validation, and final judgment.

Good files to show:

- `/home/chafri/Documents/ThermoProject1/MyWork/AI_Overview.tex`
- `/home/chafri/Documents/ThermoProject1/MyWork/Project1_Reflection.md`
- `/home/chafri/Documents/ThermoProject1/python-scripts/ws5_aqaba_csp_analysis.py`
- `/home/chafri/Documents/ThermoProject1/MyWork/Project1_Appendix_Data_and_Repro.md`
- `/home/chafri/Documents/ThermoProject1/MyWork/Project1_Final_Report.tex`

## Project 2: What Happened

Project 2 was an ideal-cycle screening study comparing Otto, Diesel, Brayton, and Rankine cycles for a cargo/delivery drone application. The engineering question became: which cycle is the best overall fit when ideal thermodynamic performance is balanced against drone-scale packaging, weight, heat rejection, complexity, and maturity?

Main technical work:

- Built a repository structure explicitly intended for AI agents.
- Stored course materials, transcripts, recordings, prompts, examples, and references in `Information/`.
- Stored active work, logs, scripts, summaries, deliverables, and final outputs in `MyWork/`.
- Used a local knowledge system to prepare, embed, and search course/project material.
- Completed WS7 systems map, WS8 pseudocode, WS9 code/evidence package, WS10 planning worksheet, final report, final presentation, speaker notes, and supporting artifacts.
- Built Python scripts for baseline cycle comparison and final expanded analysis.
- Generated report-ready tables, figures, T-s diagrams, P-v diagrams, mission proxy outputs, sensitivity sweeps, and recommendation scoring.

Main result:

- Diesel had the strongest pure thermodynamic performance: about 63.1% baseline efficiency and the best mission-proxy range.
- Otto was close thermodynamically: about 60.2% efficiency and similar mission-proxy range.
- Otto became the best-balanced recommendation once practical drone integration was included.
- Diesel remained the main endurance-focused alternative.
- Brayton and Rankine were useful comparison cases but less practical for the drone scale.

How AI helped differently from Project 1:

- The AI was not just a helper inside the project; it helped maintain the project environment.
- New materials went through `input/`, then were sorted into stable long-term locations.
- Documentation told agents what belonged in each directory and how to work.
- The knowledge system used OpenAI embeddings for routine semantic search across `Information/` and `MyWork`.
- Gemini multimodal embeddings were tested for video-heavy context, then de-emphasized because they were more expensive.
- Search results guided which files to open, so the AI did not need to load the whole repo every time.
- Prompt logs, scripts, exported artifacts, report source, and final outputs were kept together for traceability.
- The AI did audit/review work, generated sub-agent review briefs, and helped perform final quality passes.

Project 2's key workflow improvement:

Project 1 was mostly "AI assists me with tasks." Project 2 became "AI helps operate a structured engineering repo." The repo itself became part of the AI system: folders, README files, prompts, logs, embeddings, scripts, outputs, and commits all worked together to make future AI sessions more capable.

Good files to show:

- `/home/chafri/Documents/ThermoProject2/AGENTS.md`
- `/home/chafri/Documents/ThermoProject2/README.md`
- `/home/chafri/Documents/ThermoProject2/MyWork/knowledge/README.md`
- `/home/chafri/Documents/ThermoProject2/MyWork/project_log/AI-prompts-log.md`
- `/home/chafri/Documents/ThermoProject2/MyWork/deliverables/2026-04-17_WS10-presentation-planning-worksheet.md`
- `/home/chafri/Documents/ThermoProject2/MyWork/project_log/artifacts/2026-04-10_WS9-project-c-cleaned-prompt.md`
- `/home/chafri/Documents/ThermoProject2/MyWork/project_log/python_scripts/2026-04-10_project-c-final-analysis.py`
- `/home/chafri/Documents/ThermoProject2/MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex`
- `/home/chafri/Documents/ThermoProject2/MyWork/deliverables/final_project_c/README.md`

## The Best Showcase Narrative

Open with the comparison:

> In Project 1, I learned how useful AI could be for engineering work. In Project 2, I learned that AI gets much better when the whole repo is designed for it.

Then show the evolution:

1. Project 1: AI as assistant
   - Brainstormed locations.
   - Helped write code.
   - Helped debug and document.
   - Helped assemble report material.
   - Main problem: context could get messy, and I sometimes let AI do too much.

2. Project 2: AI as managed engineering workflow
   - Repository had operating instructions in `AGENTS.md`.
   - Raw materials and working files were separated.
   - Search/indexing let AI retrieve context by meaning.
   - Logs preserved prompts and decisions.
   - Scripts generated reproducible outputs.
   - Final report directly referenced generated tables and figures.

3. Human role
   - The AI could organize, retrieve, draft, code, and review.
   - The human still had to choose assumptions, judge reasonableness, catch bad wording, verify results, and own the recommendation.

## Suggested 5-Minute Show-And-Tell Plan

### 0:00-0:30 - Set the hook

"I want to show the difference between using AI as a chatbot and using AI as part of an engineering workflow."

Show:

- Project 1 and Project 2 folders side by side.

### 0:30-1:30 - Project 1 recap

Show:

- `ThermoProject1/MyWork/AI_Overview.tex`
- `ThermoProject1/python-scripts/ws5_aqaba_csp_analysis.py`
- `ThermoProject1/MyWork/Project1_Appendix_Data_and_Repro.md`

Say:

- AI helped with brainstorming, coding, debugging, report writing, and documentation.
- The engineering result was CSP plus thermal storage for Aqaba, improving unmet energy by about 33%.
- The process taught both confidence and caution: AI made me faster, but I still needed to verify assumptions and outputs.

### 1:30-3:20 - Project 2 as the main event

Show:

- `ThermoProject2/AGENTS.md`
- `ThermoProject2/README.md`
- `ThermoProject2/MyWork/knowledge/README.md`
- `ThermoProject2/MyWork/project_log/AI-prompts-log.md`

Say:

- Project 2 was maintained differently from the beginning.
- The repo had rules for agents: check `input/`, sort materials, update docs, run knowledge sync, keep commits clean.
- The knowledge system made `Information/` and `MyWork/` semantically searchable.
- OpenAI embeddings became the default routine search; Gemini was tested for multimodal video retrieval but was not used by default because of cost.
- This reduced context overload because the AI could search for the relevant context instead of rereading everything.

### 3:20-4:20 - Engineering output

Show:

- `ThermoProject2/MyWork/project_log/python_scripts/2026-04-10_project-c-final-analysis.py`
- `ThermoProject2/MyWork/deliverables/final_project_c/figures/`
- `ThermoProject2/MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex`

Say:

- The script compared Otto, Diesel, Brayton, and Rankine cycles.
- It generated the tables and figures used in the report.
- Diesel led thermodynamically, but Otto was recommended as the best balanced drone-scale choice after practical integration was considered.

### 4:20-5:00 - Close with reflection

Say:

- The big lesson was not "AI did my project."
- The real lesson was "I learned to manage AI agents as part of a traceable engineering process."
- Project quality came from structure: organized context, searchable references, prompt logs, reproducible scripts, generated artifacts, and human review.

## Best One-Sentence Takeaway

I used Project 1 to learn how AI can accelerate engineering work, then used Project 2 to build a repo where AI could help manage the work itself: organizing materials, searching embedded context, maintaining logs, producing reproducible scripts, and keeping the final recommendation traceable.

## Likely Questions and Good Answers

### Did AI do the project for you?

AI did a lot of the execution, but I directed the scope, chose assumptions, reviewed outputs, asked for revisions, and owned the final recommendations. The repo shows that process through prompts, scripts, outputs, and report source.

### What was the biggest technical AI improvement from Project 1 to Project 2?

Embedding-based retrieval. Instead of giving the AI every transcript and file at once, I used a knowledge index so it could search for relevant context, then open only the files that mattered.

### Why use OpenAI embeddings by default?

OpenAI text embeddings were cheaper and worked well for routine text search. Gemini multimodal search was useful for videos and visual course material, but it was too expensive for everyday repo sync.

### What should someone copy from this workflow?

Use a clear repo structure, preserve raw inputs separately from working outputs, keep a prompt log, make scripts reproducible, and use retrieval before asking AI to synthesize across a large project.

### What would you do differently next time?

I would define verification checkpoints earlier. AI can move quickly, but engineering quality depends on checking assumptions, units, edge cases, and whether the result is actually defensible.
