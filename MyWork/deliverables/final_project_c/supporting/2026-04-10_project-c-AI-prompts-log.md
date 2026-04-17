<!---(Each entry should correspond to a topic of inquiry which may have many prompts.
        At least one entry per session is required.
        Start a new entry for each new topic being explored and answer questions in a
        concise manner. Model responses are not to be recorded, ONLY PROMPTS AND PROCESS ANALYSIS.)-->
## Entry — 2026-04-06
**Context:** Beginning WS7 systems-mapping work for Project 2 after losing continuity on prior progress.

**Intent:** Recover prior project decisions, identify the instructor's expectations from the recorded workshop lectures, and build a complete systems-map submission artifact.

**Prompt:**
```
[GPT-5 Codex]
i want to start working on WS7 assignment. I dont rememeber previous work I have done. Please help me think about how to do this. make sure your answer is grounding in instructions from the zoom lectures recorded

----
[GPT-5 Codex]
ok, so lets work on this together step by step. what cycle should we pick first

----
[GPT-5 Codex]
ok, i want you to do the full assignment so I can compare. Please do the full assignment front to back, in completness.
```
**Response Summary:** The AI searched the repo, recovered the saved project scope, extracted guidance from the March 31 and April 2 workshop transcripts, and drafted a full WS7 systems-map document for the thermodynamic cycle comparison project.

**What I Did With It:** I used the recovered context and drafted map as a starting submission artifact to compare against my own thinking and revise if needed.

**Reflection:** AI was most useful here for retrieval, organization, and turning lecture guidance into a structured draft. The engineering value still depends on checking that the map matches the intended project scope and assumptions.

## Entry — 2026-04-06
**Context:** Revising WS7 after reviewing newly added screenshots, slide decks, and multimodal Gemini search results from the workshop recordings.

**Intent:** Determine what the professor actually meant by a systems map and replace the earlier overly broad flowcharts with a more accurate analysis-focused map.

**Prompt:**
```
[GPT-5 Codex]
I just added a bunch of stuff, including some screenshots, into the repo. I want you to look at all those examples and the rest of the project and the latest powerpoints I added to figure out how to best approch WS7. tell me the point of WS7, and what the professor is looking for. do a mix of embedding search, as well as manual search by looking at the screenshots directly

----
[GPT-5 Codex]
ok i added gemini embeddings for the videos, so please use that to search the videos better and get an even better idea of what to do for this, then talk to me about it

----
[GPT-5 Codex]
ok, please get rid of the old flow charts and make a new one that is actually what it is suposed to be
```
**Response Summary:** The AI used transcript search, screenshot inspection, slide review, and Gemini multimodal video retrieval to confirm that WS7 should be a compact analysis map showing inputs, equations, flow, outputs, and suitability rather than a full project-lifecycle chart.

**What I Did With It:** I replaced the earlier WS7 chart set with a single cleaner systems map that follows the example style shown in class more closely.

**Reflection:** AI was especially helpful for cross-checking text-based interpretation against visual examples from slides and video. The revision showed that multimodal retrieval was useful not just for finding information faster, but for correcting the framing of the engineering artifact itself.

## Entry — 2026-04-06
**Context:** Beginning WS8 after completing the revised WS7 systems map for the thermodynamic cycle comparison project.

**Intent:** Verify the workshop expectations for pseudocode and produce a submission-ready pseudocode document that matches the systems map and Project C scope.

**Prompt:**
```
[GPT-5 Codex]
now please do WS8. do some searching to make sure you do it right, then make the psudocode
```
**Response Summary:** The AI searched the April 2 workshop transcript, the WS8 prompt, the Week 12 slide deck, the screenshot notes, and the reference example pseudo-code context, then drafted a step-by-step pseudocode document tailored to the cargo/delivery drone cycle-comparison project.

**What I Did With It:** I used the pseudocode draft as the current WS8 deliverable and kept it aligned with the revised WS7 systems map.

**Reflection:** AI was most helpful for translating general lecture guidance into a structured algorithm for my specific project. The useful part was not just drafting text quickly, but making sure the pseudocode stayed tied to the system map, outputs, and figure plans.

## Entry — 2026-04-06
**Context:** Preparing the WS8 pseudocode for direct submission after the full draft was already completed.

**Intent:** Create a cleaner submission-ready file that contains only the pseudocode with no extra explanatory framing.

**Prompt:**
```
[GPT-5 Codex]
ok, please make a submission ready file that only has the psudocode in it.
```
**Response Summary:** The AI created a separate WS8 submission file containing only the pseudocode modules and steps.

**What I Did With It:** I kept the full draft for reference and used the stripped-down version as the cleaner submission artifact.

**Reflection:** AI was useful for quickly reshaping the same content for a different deliverable format without changing the underlying analysis logic.

## Entry — 2026-04-10
**Context:** Interpreting the newly provided WS9 submission prompt and connecting it back to the broader Project 2 AI documentation requirements.

**Intent:** Process the staged WS9 prompt file, refresh the OpenAI knowledge index, and determine what the instructor is actually asking for in Workshop 9.

**Prompt:**
```
[GPT-5 Codex]
process the input file, embed it with openAI, (not gemini) then do a search for ws9 stuff and tell me what ws9 is actually looking for
```
**Response Summary:** The AI organized the WS9 prompt into course materials, rebuilt the OpenAI-only retrieval index, used meaning-based search across the repo to surface the most relevant workshop and AI-documentation sources, and concluded that WS9 is asking for a compact evidence package showing how AI was used to generate code and outputs for Project 2.

**What I Did With It:** I used the result both to understand WS9 and to intentionally load the most relevant repo context into the AI workflow before asking for a plan and then an implementation pass. That clarified that WS9 is not asking for the full final AI log by itself, but for the key ingredients that should also feed into the final AI documentation template submission.

**Reflection:** AI was helpful for tying a very short assignment prompt back to the surrounding course guidance and examples. A big benefit was using OpenAI embeddings plus semantic retrieval to search the repo by meaning instead of only exact keywords, then grounding the answer in the surfaced files before deciding what the workshop deliverable meant.

## Entry — 2026-04-10
**Context:** Building the first actual Project C analysis script after completing the WS7 systems map, WS8 pseudocode, and the earlier WS9 retrieval step that loaded the most relevant repo context.

**Intent:** Use AI to turn the planned cycle-comparison workflow into a real baseline Python script, plus the supporting context, prompt, explanation, and output artifacts required for WS9, while keeping the workflow traceable to repo search and documentation.

**Prompt:**
```
[GPT-5 Codex]
You are helping with ME 401 Project 2, Project C.

Use the repo context surfaced from the WS9 retrieval step. I am comparing the Otto, Diesel, Brayton, and Rankine cycles for a cargo or delivery drone application. I already have a systems map and pseudocode, and now I need a real baseline Python script for Workshop 9.

Please write a beginner-friendly but well-structured Python script that:

1. Uses clearly labeled assumptions at the top of the file.
2. Compares Otto, Diesel, Brayton, and Rankine at one baseline design point each.
3. Calculates at minimum:
   - thermal efficiency
   - one additional comparable performance metric such as net specific work
4. Stores the results in a structured table that can be saved to disk.
5. Produces at least one clean comparison figure that I could later reuse in my report.
6. Includes a short recommendation layer that combines the thermodynamic results with brief practical notes for drone use.
7. Uses readable function-based organization with one calculation block per cycle and a common output section.
8. Keeps the model explicitly idealized and transparent rather than pretending to be a validated propulsion design.

Important constraints:
- Assume I am still learning Python, so clarity matters.
- Make the script runnable from the repo root using the local `.venv`.
- If extra packages are needed, install them in `.venv` and include a requirements file.
- If Rankine needs property data, use a clearly documented simplified baseline approach unless a heavier dependency is clearly worth it.
- Add concise comments where they help explain non-obvious calculations.
- Keep the workflow traceable enough that I can explain how AI used repo context rather than just answering from nowhere.

Also provide:
- a short explanation of what the code does
- a representative code snippet that shows the core structure clearly
```
**Response Summary:** The AI produced a baseline Project C Python workflow with one function per cycle, saved results tables, a comparison figure, a context file, an explanation, and a representative snippet for the WS9 package, using the earlier repo-search step as the grounding context.

**What I Did With It:** I kept the general AI-produced workflow, but tightened the project framing, verified the formulas and assumptions, chose a simplified Rankine baseline instead of a heavier property-library dependency, explicitly steered the agent to install the needed packages in `.venv`, added a local `requirements.txt`, and ran the script to generate the saved table and figure outputs.

**Reflection:** AI was useful for accelerating the transition from repo-grounded search to planning and then runnable code, especially in keeping the script organized and well documented. The important limit is that the engineering assumptions still had to be checked and made explicit, and I still needed to steer the workflow when I wanted dependency installation handled differently.

## Entry — 2026-04-10
**Context:** Final project completion pass after WS7, WS8, and WS9 already existed in the repo, but the actual final report and 5-minute pitch deliverables were still missing.

**Intent:** Audit the whole repo, determine exactly what still needed to be done, finish the missing deliverables on a new branch, keep the prompt trail complete, and prepare targeted review notes for follow-up AI reviewers.

**Prompt:**
```
[GPT-5 Codex]
figure out what still needs to be done to finish this project 100%. I expect you to work for many hours, itterating and itterating untill the final result is perfect. after you believe you are done, I would like you to spawn multible sub agents to review your work and double check everything. you should think about things as you do them, and write down things you would like the sub agents to review in files so that the agents can just look at that file to figure out what you want feedback on. I want you to make a new git branch for all this. Make sure you document all AI prompting, like this prompt here.
Do a thoughough search in the repo, and figure out what still needs doing. then go after it and finish the project completly.

----
[GPT-5 Codex]
i want all report and stuff to be done in latex.

----
[GPT-5 Codex]
do one more pass and ensure everything is as it should be
```
**Response Summary:** The AI audited the repo and assignment materials, created a new branch, documented the completion checklist and sub-agent review targets, built a new final-analysis Python script with stronger figures and tables, and produced a LaTeX report, Beamer presentation, speaker notes, calendar-proof artifact, and supporting README files. After a multi-agent review pass, it then tightened the package again by adding `P-v` diagrams, a common-output mission proxy, recommendation-robustness checks, a self-contained submission copy of the AI log, and stronger presentation reflection content.

**What I Did With It:** I used the AI output as the actual completion workflow, not just as advice. I kept the old WS9 artifact for traceability, accepted the stronger final analysis package, and kept the new report/presentation pipeline tied directly to the exported figures and tables so the written deliverables stayed grounded in reproducible outputs. I also used the review-agent findings to do one more quality pass instead of stopping at the first “done” state.

**Reflection:** AI was most helpful here as a repo-scale completion partner: auditing what was missing, upgrading code, packaging the project, and then critiquing the result from multiple angles. The important limit is that the final recommendation still required judgment, especially because Otto and Diesel stayed close enough that assumptions about integration and mission emphasis could change the answer.

## Entry — 2026-04-17
**Context:** Revising the final Project C report after user feedback on awkward wording, table formatting, the Cycle Models equation paragraph, CoolProp context, baseline-assumption justification, limitations wording, AI-use honesty, and conclusion tone.

**Intent:** Make the report sound more human, fix the visual/prose issue around the thermal-efficiency equation, explain why the baseline values were chosen, introduce CoolProp clearly, reduce trailing zeros in tables, and make the AI-assisted engineering section match the actual workflow described in WS10 and the prompt logs.

**Prompt:**
```
[GPT-5 Codex]
here is some feedback on the final report including things i want you to change.

I dont like the frasing here under assumptinos section "They are
included because the project objective is system selection, not pure textbook ranking." this is classic AI slop doing "its this, not that" and doesnt read well. rephrase this

i provided an image of something that is strange to me in section 3.1, the formula seems to cut off the pragraph mid sentance and it is weird. please fix this.

Also, this coolProp thing is mentioned, but not introduced. please into it somewhere.

You need to go into why the numbers were chosen as a plausible first pass in section 3.1

I dont like this sentance in section 3.2 "Its purpose is simply to make the recommendation logic visible instead of hiding it inside narrative prose." please change the wording of the whole paragraph to be less sensational, just stating that this is not optimized and just a transparent attempt to pick something that makes sense or something like that

Many of the tables are hard to look at because of so many trailing zeros, please fix that

I dont like the wording in section 5.4, "The practical-fit matrix is informed engineering judgment, not measured hardware data, so the
Otto-Diesel split should be interpreted with visible uncertainty" please update it to sound less like how it sounds and more human. (it sounds like ai slop). in that same section it is said "These limits do not invalidate the recommendation. They define the boundary between a
credible screening study and a true propulsion design effort." i also do not like that sentance and would like you to change it.

The AI-assisted engineering and reproducibility section is not really honest, i used AI heavily and would like this section to reflect how i used it. check my recently turned in WS10 fore some more details on that, and check the logs.

The last paragraph in the conclusion is very AI sounding please refrase it. it sounds kinda 4th wall break like.

feel free to spawn subagents where you think would help you so that you dont get overloaded from tasks and context
```
**Response Summary:** The AI inspected the report source, WS10 worksheet, prompt logs, and project completion log; spawned a subagent to summarize the AI-use evidence; revised the LaTeX report sections named in the feedback; updated the analysis script so generated LaTeX tables trim trailing zeros; regenerated the report tables and analysis summary; rebuilt the final PDF; and verified the relevant PDF text output.

**What I Did With It:** I used the AI revision pass to clean up the submitted report package while preserving the reproducible pipeline. The report now says AI was used heavily and describes the workflow as AI-assisted engineering management rather than minor writing help.

**Reflection:** This revision was useful because it corrected tone and honesty, not just grammar. The strongest improvement was making the AI-use section match the actual process recorded in WS10 and the logs.

## Entry — 2026-04-17
**Context:** Final wording cleanup in Section 6 of the Project C report.

**Intent:** Replace the phrase "treated as a black box" with a more natural sentence about traceability.

**Prompt:**
```
[GPT-5 Codex]
last thing, i dont like the wording in section 6 "instead of treated as a black box". this feels like AI so rewrite the last sentance.
```
**Response Summary:** The AI revised the final sentence of Section 6 to say that the report can be traced from assumptions to final outputs, then rebuilt the PDF.

**What I Did With It:** I used the revision as the final wording cleanup for the AI-assisted engineering section.

**Reflection:** Small phrasing changes matter because the report should sound like a real engineering reflection, not generic AI disclosure language.
