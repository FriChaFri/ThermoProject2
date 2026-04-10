# WS9 Prompt and Workflow Notes

This file is meant to reflect the real WS9 prompt sequence and workflow more accurately than a single polished coding prompt.

## Actual starting prompt

```text
[GPT-5 Codex]
process the input file, embed it with openAI, (not gemini) then do a search for ws9 stuff and tell me what ws9 is actually looking for
```

## Why that first prompt mattered

That first prompt was not only for my own understanding. I was also using it to load the most relevant repo context into the AI agent's working context before asking for a plan and then asking for code.

The important workflow details were:

- I keep class materials, workshop prompts, transcripts, and related references in this repo.
- The AI agent can use the repo-local knowledge system to embed those files with OpenAI and do meaning-based searching across them.
- I specifically wanted OpenAI embeddings, not Gemini, because OpenAI is the routine workflow in this repo and I did not want Gemini used here.
- I do not want the agent to blindly read everything in the repo. I want it to search semantically first, then open only the important files that come up from searching.
- I wanted this documented because I think the meaning-based search workflow is a real and interesting part of how I am using AI on this project.

## Repo structure explanation I wanted captured

```text
I keep class and project material organized in this repo so the AI agent can use it as context without me re-uploading everything every time.

`Information/` holds course-facing materials such as workshop transcripts, assignment prompts, and references from class.
`MyWork/` holds my active project materials, deliverables, logs, and scripts.

My workflow is:
1. Process newly added input files.
2. Embed searchable content with OpenAI.
3. Use meaning-based search to find the most relevant workshop or project context.
4. Open only the surfaced files that seem important.
5. Use that grounded context to plan and implement the next step.
```

## More accurate implementation prompt after the retrieval step

```text
You are helping with ME 401 Project 2, Project C.

Use the repo context surfaced from the WS9 retrieval step. I am comparing the Otto, Diesel, Brayton, and Rankine cycles for a cargo or delivery drone application. I already have a systems map and pseudocode in the repo, and now I need a real baseline Python script for Workshop 9.

Please build a beginner-friendly but well-structured Python workflow that:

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
- Keep the workflow traceable enough that I can explain how AI used repo context rather than just answering from nowhere.
- If Rankine needs property data, use a clearly documented simplified baseline approach unless a heavier dependency is clearly worth it.
- Add concise comments where they help explain non-obvious calculations.

Also provide:
- a short explanation of what the code does
- a representative code snippet that shows the core structure clearly
```

## What actually happened after that

- I asked the agent to make a plan after the WS9 retrieval step.
- I then asked the agent to implement that plan.
- During implementation, I noticed it was heading toward a dependency-light workaround, so I explicitly steered it to install the needed packages and include a `requirements.txt`.

That steering is part of the real workflow and should be documented as part of the AI collaboration process.
