# Example: Finding Project Warnings And Mistakes

Goal: find the main places where Project 2 materials warn about mistakes, weak process, missing requirements, or things to avoid.

This is an example search workflow, not a perfect exhaustive audit. The important idea is to combine embedding search, exact text search, and direct source verification.

## Step 1: Start Broad With Embedding Search

Command:

```bash
.venv/bin/python -m thermo_knowledge search "warnings from the instructor about what not to do" --provider openai --limit 3
```

Output:

```json
{
  "query": "warnings from the instructor about what not to do",
  "provider": "openai",
  "results": [
    {
      "rank": 1,
      "collection": "openai_text",
      "distance": 0.7140630483627319,
      "score": 0.642968,
      "source_path": "Information/course_materials/2026-03-26_project-2-workshop-topic-selection_transcript.txt",
      "title": "2026-03-26_project-2-workshop-topic-selection_transcript",
      "modality": "text",
      "chunk_index": 18,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "object, but,\nBut that's all we are right now.\nGood morning.\nThat's cool. Nice.\nOkay, maybe we'll do\u2026 Blue, one more. What about you guys?\nGonna try a\n\nnd do so.\nAnalyzing negative, or no, auto and diesel cycles?\nFor either, like, drag racing cars.\nOr a bite.\nMaybe I can do direct tracing? Cool! Cool!\nI just wanted to drag race, I think that would be so freaking awesome.\nI would like to have the op"
    },
    {
      "rank": 2,
      "collection": "openai_text",
      "distance": 0.7157905697822571,
      "score": 0.642105,
      "source_path": "Information/course_materials/Project 2 Overview.vtt",
      "title": "Project 2 Overview",
      "modality": "text",
      "chunk_index": 4,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "ewes: Something that is being worked on.\n\n## 00:03:54.050 --> 00:04:00.990\nMax Hewes: Outside of class to produce a high-quality, analysis and Report.\n\n## 00:04:04.910 --> 00:04:10.830\nMax Hewes: what is success here? This is the rubric, from the project document.\n\n## 00:04:12.080 --> 00:04:30.879\nMax Hewes: You will notice that 10% of the grade is the AI use documentation. This will be due with t"
    },
    {
      "rank": 3,
      "collection": "openai_text",
      "distance": 0.719099760055542,
      "score": 0.64045,
      "source_path": "MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md",
      "title": "2026-04-10_subagent-review-brief",
      "modality": "text",
      "chunk_index": 3,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "yWork/deliverables/`\n- `MyWork/project_log/AI-prompts-log.md`\n- `MyWork/project_log/artifacts/2026-04-10_project-completion-audit.md`\n\n## What To Flag\n\n- factual or thermodynamic mistakes\n- missing rubric items\n- places where assumptions are hidden rather than stated\n- mismatches between code outputs and report/slide claims\n- anything that would make the project feel unfinished or unprofessional"
    }
  ]
}
```

Commentary:

- Rank 1 was not useful. The preview is mostly class conversation, not a warning.
- Rank 2 was useful because it points to the project overview and rubric expectations.
- Rank 3 was useful, but it is a project review note, not instructor material. It tells us what to audit.

Lesson: broad wording can find useful leads, but it also returns weak matches.

## Step 2: Search A Specific Warning Theme

Command:

```bash
.venv/bin/python -m thermo_knowledge search "do not blindly trust AI or code output" --provider openai --limit 3
```

Output:

```json
{
  "query": "do not blindly trust AI or code output",
  "provider": "openai",
  "results": [
    {
      "rank": 1,
      "collection": "openai_text",
      "distance": 0.4707104563713074,
      "score": 0.764645,
      "source_path": "Information/course_materials/2026-04-02_project-2-workshop-pseudocode-planning_transcript.txt",
      "title": "2026-04-02_project-2-workshop-pseudocode-planning_transcript",
      "modality": "text",
      "chunk_index": 7,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "it\u2026 I'm not going to grade you based on your sentence structure. If you don't want to write full sentences, that's totally fine. But, you know, thing\n\ns that you understand in plain language\nThat are very, very detailed steps, steps step-by-step describing your algorithm. Code is very step-oriented, right? There's a bajillion steps to do one little thing, right? So, breaking things down into their"
    },
    {
      "rank": 2,
      "collection": "openai_text",
      "distance": 0.51682448387146,
      "score": 0.741588,
      "source_path": "Information/reference_examples/ME-401-project2-example/README.md",
      "title": "README",
      "modality": "text",
      "chunk_index": 2,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "project was developed using AI assistance for scoping, equation structuring, and code scaffolding. All equations, assumptions, and results were revie\n\nwed, understood, and verified independently. The guiding principle throughout: every model produced with AI assistance must be explainable and reproducible by the author without it."
    },
    {
      "rank": 3,
      "collection": "openai_text",
      "distance": 0.5576577186584473,
      "score": 0.721171,
      "source_path": "MyWork/meta/2026-06-12_AI-showcase-brief.md",
      "title": "2026-06-12_AI-showcase-brief",
      "modality": "text",
      "chunk_index": 9,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "ows that process through prompts, scripts, outputs, and report source.\n\n### What was the biggest technical AI improvement from Project 1 to Project 2?\n\nEmbedding-based retrieval. Instead of giving the AI every transcript and file at once, I used a knowledge index so it could search for relevant context, then open only the files that mattered.\n\n### Why use OpenAI embeddings by default?\n\nOpenAI text"
    }
  ]
}
```

Commentary:

- Rank 1 was very useful. It pointed to the exact workshop transcript about pseudocode preventing blind trust in AI.
- Rank 2 was useful as an example-project principle, but it is not our project's own instruction.
- Rank 3 was not useful for finding warnings; it is more about the repo's AI workflow.

## Step 3: Search For Hidden Assumptions

Command:

```bash
.venv/bin/python -m thermo_knowledge search "hidden assumptions missing assumptions unclear assumptions" --provider openai --limit 3
```

Output:

```json
{
  "query": "hidden assumptions missing assumptions unclear assumptions",
  "provider": "openai",
  "results": [
    {
      "rank": 1,
      "collection": "openai_text",
      "distance": 0.5849291086196899,
      "score": 0.707535,
      "source_path": "Information/course_materials/2026-project-2-workshop-zoom-summaries.md",
      "title": "2026-project-2-workshop-zoom-summaries",
      "modality": "text",
      "chunk_index": 6,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "den assumptions or unclear logic.\n\n## Progression Across the Three Workshops\n\nTaken together, these workshops describe a clear sequence for Project 2:\n\n1. Choose a topic and narrow it to a meaningful engineering question.\n2. Identify motivations, tools, equations, data needs, and knowledge gaps.\n3. Build a systems map that shows the project structure and flow.\n4. Translate that structure into deta"
    },
    {
      "rank": 2,
      "collection": "openai_text",
      "distance": 0.6077742576599121,
      "score": 0.696113,
      "source_path": "MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md",
      "title": "2026-04-10_subagent-review-brief",
      "modality": "text",
      "chunk_index": 3,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "yWork/deliverables/`\n- `MyWork/project_log/AI-prompts-log.md`\n- `MyWork/project_log/artifacts/2026-04-10_project-completion-audit.md`\n\n## What To Flag\n\n- factual or thermodynamic mistakes\n- missing rubric items\n- places where assumptions are hidden rather than stated\n- mismatches between code outputs and report/slide claims\n- anything that would make the project feel unfinished or unprofessional"
    },
    {
      "rank": 3,
      "collection": "openai_text",
      "distance": 0.6286780834197998,
      "score": 0.685661,
      "source_path": "MyWork/project_log/artifacts/2026-04-10_WS9-project-c-context.md",
      "title": "2026-04-10_WS9-project-c-context",
      "modality": "text",
      "chunk_index": 2,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "nkine, use a clearly documented simplified baseline if a full steam-property package is not introduced\n- make the outputs reusable in the final report\n\n## Alignment with earlier workshop work\n\n- WS7 established the project flow from assumptions to calculations to outputs and recommendation\n- WS8 established the pseudocode structure for defining assumptions, evaluating each cycle, generating figure"
    }
  ]
}
```

Commentary:

- Rank 1 was useful as a summary of the workshop warning.
- Rank 2 was useful for project-audit categories.
- Rank 3 was useful because it found a concrete project-specific warning: the Rankine baseline must be clearly documented if a full steam-property package is not introduced.

## Step 4: Search For Easy-To-Miss Rubric Items

Command:

```bash
.venv/bin/python -m thermo_knowledge search "rubric items that are easy to miss" --provider openai --limit 3
```

Output:

```json
{
  "query": "rubric items that are easy to miss",
  "provider": "openai",
  "results": [
    {
      "rank": 1,
      "collection": "openai_text",
      "distance": 0.4870450496673584,
      "score": 0.756477,
      "source_path": "MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md",
      "title": "2026-04-10_subagent-review-brief",
      "modality": "text",
      "chunk_index": 3,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "yWork/deliverables/`\n- `MyWork/project_log/AI-prompts-log.md`\n- `MyWork/project_log/artifacts/2026-04-10_project-completion-audit.md`\n\n## What To Flag\n\n- factual or thermodynamic mistakes\n- missing rubric items\n- places where assumptions are hidden rather than stated\n- mismatches between code outputs and report/slide claims\n- anything that would make the project feel unfinished or unprofessional"
    },
    {
      "rank": 2,
      "collection": "openai_text",
      "distance": 0.48824453353881836,
      "score": 0.755878,
      "source_path": "Information/course_materials/2026-04-10_final-5-minute-pitch-rubric.docx",
      "title": "2026-04-10_final-5-minute-pitch-rubric",
      "modality": "text",
      "chunk_index": 1,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "Final 5-Minute Pitch Rubric (10 Points Total)"
    },
    {
      "rank": 3,
      "collection": "openai_text",
      "distance": 0.5670419931411743,
      "score": 0.716479,
      "source_path": "MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md",
      "title": "2026-04-10_subagent-review-brief",
      "modality": "text",
      "chunk_index": 2,
      "slide_number": null,
      "segment_index": null,
      "start_seconds": null,
      "end_seconds": null,
      "preview": "t least 2 to 3 useful figures/plots?\n- Is the AI prompting/documentation trail complete and internally consistent?\n\n### 3. Presentation/report quality\n\n- Is the report structure easy to follow?\n- Are the visuals readable and correctly interpreted?\n- Are any sections too thin, repetitive, or unsupported?\n- Are there obvious wording, formatting, or professionalism issues?\n\n### 4. Reproducibility\n\n- "
    }
  ]
}
```

Commentary:

- Rank 1 and Rank 3 were useful for audit categories.
- Rank 2 was useful because it points to the actual pitch rubric, but the preview was too short. I would open the file or prepared markdown next.

## Step 5: Use Exact Search To Catch Phrases

Command:

```bash
rg -n -i "blind trust|jump straight to coding|hidden assumptions|unclear logic|missing rubric|mismatches|thermodynamic mistakes|do not need the output|no question about" Information MyWork -g '!MyWork/knowledge/runtime/**' | head -n 80
```

Output:

```text
MyWork/meta/Project-2-video-summary.md:151:- Do not jump straight to coding.
Information/course_materials/2026-project-2-workshop-zoom-summaries.md:75:- Detailed pseudocode helps reduce blind trust in AI-generated code.
Information/course_materials/2026-project-2-workshop-zoom-summaries.md:81:This workshop establishes that Project 2 should be implemented as a designed workflow, not as improvised code. A strong next step is to build pseudocode detailed enough that AI can help with implementation without introducing hidden assumptions or unclear logic.
MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:59:- factual or thermodynamic mistakes
MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:60:- missing rubric items
MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:62:- mismatches between code outputs and report/slide claims
Information/course_materials/2026-04-02_project-2-workshop-pseudocode-planning_transcript.txt:74:prevents blind trust in AI, because you know exactly what the AI is writing, right? You know the type of analysis, you know what you're looping over, you know all of your different parameters and stuff, so this is, really crucial for, utilizing AI effectively, and not just putting blind trust into something, because
Information/course_materials/Project 2 Overview.vtt:121:Max Hewes: These should be easy to find and define in your report. There should be no question about
Information/course_materials/Project 2 AI Documentation.vtt:33:Max Hewes: the prompt that you are using. We do not need the output, just the prompt that you are using. You will record each prompt. If you switch up your model, just note that, and then put the prompt. So, each entry can have many prompts and a single response. So, one single context declaration.
```

Commentary:

- This exact search was more useful than the broad semantic query for direct warning phrases.
- It confirmed the strongest themes: blind trust in AI, jumping to code too early, hidden assumptions, unclear logic, missing rubric items, mismatched outputs, and AI documentation rules.
- It missed some ideas unless the exact words appeared, so I would not use `rg` alone.

## Step 6: Search For Project-Specific Fixes Or Mistakes

Command:

```bash
rg -n -i "formula seems|CoolProp|plausible first pass|AI slop|not introduced|trailing zeros|final recommendation" MyWork/project_log MyWork/deliverables/final_project_c -g '!*.pdf' | head -n 80
```

Output:

```text
MyWork/project_log/artifacts/2026-04-10_WS9-project-c-context.md:34:- for Rankine, use a clearly documented simplified baseline if a full steam-property package is not introduced
MyWork/project_log/completed_logs/2026-04-10_project-completion-session-log.md:32:| 2 | analysis upgrade only if needed | built a new final analysis script with CoolProp, three figures, and exported tables | more work than planned |
MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex:117:    \item Rankine uses an idealized steam cycle with water properties from \texttt{CoolProp}, an open-source property library that returns water/steam enthalpy, entropy, and quality values from thermodynamic states \cite{coolprop}.
MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex:137:The other reported metrics are net specific work and heat added per unit mass. Otto, Diesel, and Brayton use standard ideal-cycle state relations with fixed air-standard constants. For the Rankine case, the code calls \texttt{CoolProp}, an open-source thermophysical-property library, to calculate water/steam states such as enthalpy, entropy, and turbine-exit quality \cite{coolprop}. Raw net specific work is reported, but it is \textit{not} used directly in the cross-cycle score because the baseline heat-addition constraints are not identical across the four cycle families.
MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex:179:    \caption{Idealized cycle-state diagrams used to anchor the comparison workflow. Otto, Diesel, and Brayton are constant-specific-heat schematics. Rankine uses CoolProp water properties for the baseline steam cycle.}
MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex:315:    \item The Rankine cycle remains a screening model even with CoolProp property calculations, and the wet turbine exit would need correction in real design work.
MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex:339:\bibitem{coolprop}
MyWork/deliverables/final_project_c/report/2026-04-10_project-c-report.tex:341:\textit{CoolProp: An Open-Source Reference-Quality Thermophysical Property Library},
MyWork/project_log/python_scripts/requirements.txt:4:CoolProp==7.2.0
MyWork/project_log/python_scripts/2026-04-10_project-c-final-analysis.py:28:from CoolProp.CoolProp import PropsSI
MyWork/project_log/python_scripts/2026-04-10_project-c-final-analysis.py:1065:            "The Rankine plot uses CoolProp water properties for the baseline steam cycle."
MyWork/project_log/AI-prompts-log.md:167:**Reflection:** AI was most helpful here as a repo-scale completion partner: auditing what was missing, upgrading code, packaging the project, and then critiquing the result from multiple angles. The important limit is that the final recommendation still required judgment, especially because Otto and Diesel stayed close enough that assumptions about integration and mission emphasis could change the answer.
MyWork/project_log/AI-prompts-log.md:170:**Context:** Revising the final Project C report after user feedback on awkward wording, table formatting, the Cycle Models equation paragraph, CoolProp context, baseline-assumption justification, limitations wording, AI-use honesty, and conclusion tone.
MyWork/project_log/AI-prompts-log.md:172:**Intent:** Make the report sound more human, fix the visual/prose issue around the thermal-efficiency equation, explain why the baseline values were chosen, introduce CoolProp clearly, reduce trailing zeros in tables, and make the AI-assisted engineering section match the actual workflow described in WS10 and the prompt logs.
MyWork/project_log/AI-prompts-log.md:180:included because the project objective is system selection, not pure textbook ranking." this is classic AI slop doing "its this, not that" and doesnt read well. rephrase this
MyWork/project_log/AI-prompts-log.md:182:i provided an image of something that is strange to me in section 3.1, the formula seems to cut off the pragraph mid sentance and it is weird. please fix this.
MyWork/project_log/AI-prompts-log.md:184:Also, this coolProp thing is mentioned, but not introduced. please into it somewhere.
MyWork/project_log/AI-prompts-log.md:186:You need to go into why the numbers were chosen as a plausible first pass in section 3.1
MyWork/project_log/AI-prompts-log.md:190:Many of the tables are hard to look at because of so many trailing zeros, please fix that
MyWork/project_log/AI-prompts-log.md:193:Otto-Diesel split should be interpreted with visible uncertainty" please update it to sound less like how it sounds and more human. (it sounds like ai slop). in that same section it is said "These limits do not invalidate the recommendation. They define the boundary between a
MyWork/project_log/AI-prompts-log.md:202:**Response Summary:** The AI inspected the report source, WS10 worksheet, prompt logs, and project completion log; spawned a subagent to summarize the AI-use evidence; revised the LaTeX report sections named in the feedback; updated the analysis script so generated LaTeX tables trim trailing zeros; regenerated the report tables and analysis summary; rebuilt the final PDF; and verified the relevant PDF text output.
MyWork/deliverables/final_project_c/presentation/2026-04-10_project-c-speaker-notes.tex:31:Recommendation & 0:50 & State the final recommendation, the mission-range proxy result, and why the answer is conditional. \\
MyWork/deliverables/final_project_c/presentation/2026-04-10_project-c-speaker-notes.tex:76:Say plainly that Otto is the final recommendation for this study because it is the best balance of performance and integration simplicity. Then immediately add that Diesel still gives the best proxy range, so the answer depends on whether the mission values simplicity or endurance more strongly.
MyWork/deliverables/final_project_c/presentation/2026-04-10_project-c-presentation.tex:46:            \item Rankine used idealized steam-cycle states with CoolProp water properties.
MyWork/deliverables/final_project_c/presentation/2026-04-10_project-c-presentation.tex:50:            \item Final recommendation blended normalized efficiency with a transparent practical-fit matrix.
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:167:**Reflection:** AI was most helpful here as a repo-scale completion partner: auditing what was missing, upgrading code, packaging the project, and then critiquing the result from multiple angles. The important limit is that the final recommendation still required judgment, especially because Otto and Diesel stayed close enough that assumptions about integration and mission emphasis could change the answer.
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:170:**Context:** Revising the final Project C report after user feedback on awkward wording, table formatting, the Cycle Models equation paragraph, CoolProp context, baseline-assumption justification, limitations wording, AI-use honesty, and conclusion tone.
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:172:**Intent:** Make the report sound more human, fix the visual/prose issue around the thermal-efficiency equation, explain why the baseline values were chosen, introduce CoolProp clearly, reduce trailing zeros in tables, and make the AI-assisted engineering section match the actual workflow described in WS10 and the prompt logs.
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:180:included because the project objective is system selection, not pure textbook ranking." this is classic AI slop doing "its this, not that" and doesnt read well. rephrase this
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:182:i provided an image of something that is strange to me in section 3.1, the formula seems to cut off the pragraph mid sentance and it is weird. please fix this.
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:184:Also, this coolProp thing is mentioned, but not introduced. please into it somewhere.
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:186:You need to go into why the numbers were chosen as a plausible first pass in section 3.1
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:190:Many of the tables are hard to look at because of so many trailing zeros, please fix that
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:193:Otto-Diesel split should be interpreted with visible uncertainty" please update it to sound less like how it sounds and more human. (it sounds like ai slop). in that same section it is said "These limits do not invalidate the recommendation. They define the boundary between a
MyWork/deliverables/final_project_c/supporting/2026-04-10_project-c-AI-prompts-log.md:202:**Response Summary:** The AI inspected the report source, WS10 worksheet, prompt logs, and project completion log; spawned a subagent to summarize the AI-use evidence; revised the LaTeX report sections named in the feedback; updated the analysis script so generated LaTeX tables trim trailing zeros; regenerated the report tables and analysis summary; rebuilt the final PDF; and verified the relevant PDF text output.
MyWork/deliverables/final_project_c/figures/2026-04-10_project-c-cycle-ts-diagrams.svg:2874:   <!-- The Otto, Diesel, and Brayton plots are constant-specific-heat schematics. The Rankine plot uses CoolProp water properties for the baseline steam cycle. -->
```

Commentary:

- This was useful for finding concrete fixes already discussed in the project log.
- Some lines are duplicates because the AI prompt log was copied into the final supporting folder. That is expected.
- These are not all instructor warnings. Some are user/project review warnings about the final report.

## Step 7: Verify The Strongest Sources Directly

Command:

```bash
nl -ba "Information/course_materials/2026-04-02_project-2-workshop-pseudocode-planning_transcript.txt" | sed -n '68,80p'
```

Output:

```text
    68	I think are really beneficial for that system. What types of plots would be beneficial for you and your system? So I think planning your figures is really important for, this whole system's idea generation, defining your outputs, and then writing your pseudocode.
    69	I keep clicking the arrow, but I'm just scrolling.
    70	Okay, so, pseudocode is just plain language, right? You can choose to write it.
    71	how you want to, right? You don't… it… I'm not going to grade you based on your sentence structure. If you don't want to write full sentences, that's totally fine. But, you know, things that you understand in plain language
    72	That are very, very detailed steps, steps step-by-step describing your algorithm. Code is very step-oriented, right? There's a bajillion steps to do one little thing, right? So, breaking things down into their
    73	tiniest points that you could find possible, I think, is going to be very useful for you. This also, doing this, writing this pseudocode, and defining what you want it to do in the end.
    74	prevents blind trust in AI, because you know exactly what the AI is writing, right? You know the type of analysis, you know what you're looping over, you know all of your different parameters and stuff, so this is, really crucial for, utilizing AI effectively, and not just putting blind trust into something, because
    75	The AI might output something that you…
    76	You think maybe it's like, okay, yeah, this makes sense, kind of.
    77	But maybe they did something in the middle there in their analysis that was totally off-kilter, and something that maybe you didn't even want it to do in the first place. Maybe it had a bunch of assumptions that you really were like, man, this does not apply to my particular situation, and maybe it makes your outputs completely useless and meaningless. But maybe you don't know that because you can't read the code, because maybe you're not really good at Python. So this prevents that from happening.
    78	happening, right?
    79	So writing all of the steps in plain language really helps with that.
    80	So your pseudocode must include inputs and constraints, so very similar to your… what you wrote in your,
```

Command:

```bash
nl -ba "Information/course_materials/2026-03-31_project-2-workshop-systems-mapping_transcript.txt" | sed -n '55,76p'
```

Output:

```text
    55	Okay, so hopefully everybody's started to fill out their check-in.
    56	Okay.
    57	So just kind of give… I'm just gonna give, like, a few slide lecture before I kinda let you go and start making this thing. So, big picture…
    58	is that you're designing the analysis yourself, right? So, the last one, we kind of, did half of the analysis for you, but this time, you're not going to have that.
    59	Right, and also last time, Max kind of made, like, the Rankin thing, if you ended up going that route, so there was a lot of things that was, like, built already. But this is something that you have a lot more control, a lot more free reign over. So you're going to be designing all of it yourself. It gives you a lot more freedom, which is awesome, and I think makes it more fun, but it makes it a little bit more challenging, right? Because you have to…
    60	Decide on a lot of things yourself.
    61	You're gonna write pseudocode so that the AI isn't just outputting something you have no idea what it is, right? You need to make sure that you, know what it's doing. You don't have to know the language, the coding languages, but you need to know the steps, right? You need to know, what you want the AI to do, what you want it to write. So this pseudocode is going to be
    62	instrumental in, building and generating the analyses and things that you need, that the AI is going to help you generate.
    63	And then you're gonna be able to accurately interpret the results, right? Because you're gonna know what it's actually doing. As opposed to just telling it to do something, and
    64	being really uncertain as to what you're… you're getting as a result of that. Because it could be that it, you know, did something completely different than you were anticipating, and then the results are reflecting of that.
    65	But this way, you get a lot more full control over what it's generating and helping you do. So, think of the AI like an intern helper.
    66	So you're, like, the big engineer, and you got an intern, and you're like, hey, write me some code to do this, right? And you want these things clearly defined. These are the steps that you're looking for. So you're an engineer telling the intern what to do.
    67	So, think like an engineer. If you are an engineer, you gotta think like one. You gotta ask a lot of questions. Be asking, like, what is the system?
    68	What physics governs it? What do you want to predict? What can you change? What makes it better? Are there assumptions that I have to make? There's so many different questions you should be asking yourself. You should constantly be asking yourself questions during this entire process.
    69	So before coding, before even getting into any of that analysis stuff, you must design the pipeline initially, because it allows you to pick apart
    70	your system and your analysis, and identify if there's any key problems in your thinking or your proposed system ahead of time, so you don't have to go through all of those steps and then at the end be like, okay.
    71	I… I…
    72	Actually, this doesn't even make sense to do, right? So you need to make sure to clearly define everything before you actually go do it. It's kind of like making your design for, like, senior design.
    73	And then, after you've done your design, then you go build it, right? Because you don't want to build something preemptively, and then in the end, find out, oh, like, this totally doesn't work because it's, you know, I built this frickin', like, heat exchanger out of, like.
    74	A lot of, like, wax, right?
    75	Or something, I don't know.
    76	So a systems map is a visual map, a visual representation of all of your
```

Command:

```bash
nl -ba "MyWork/knowledge/runtime/prepared_sources/Information/course_materials/Project 2 Overview.md" | sed -n '72,104p'
```

Output:

```text
    72	
    73	## 00:04:04.910 --> 00:04:10.830
    74	Max Hewes: what is success here? This is the rubric, from the project document.
    75	
    76	## 00:04:12.080 --> 00:04:30.879
    77	Max Hewes: You will notice that 10% of the grade is the AI use documentation. This will be due with the PDF. I will not be, providing an opportunity to turn this in after. When you turn in your report, you need to also turn in the Markdown formatted template that is provided with all of your prompts.
    78	
    79	## 00:04:31.100 --> 00:04:48.240
    80	Max Hewes: This is going to be a little harsher, and we're going to talk about this, but it's very crucial that we get in the habit of practicing this. I think it's a very good thing to take with you into the future and offer as a meaningful way to
    81	
    82	## 00:04:48.710 --> 00:04:51.170
    83	Max Hewes: ethically engage with generative AI.
    84	
    85	## 00:04:52.110 --> 00:04:56.699
    86	Max Hewes: The rest of this should be pretty clear. We can talk about
    87	
    88	## 00:04:57.970 --> 00:05:04.600
    89	Max Hewes: how I came up with the template for my report, but…
    90	
    91	## 00:05:05.000 --> 00:05:13.729
    92	Max Hewes: These should be easy to find and define in your report. There should be no question about
    93	
    94	## 00:05:14.060 --> 00:05:20.160
    95	Max Hewes: how these are being handled, and where I can find them as the person.
    96	
    97	## 00:05:21.160 --> 00:05:22.640
    98	Max Hewes: Reading your report.
    99	
   100	## 00:05:27.560 --> 00:05:31.900
   101	Max Hewes: So… In summation, we have a rubric.
   102	
   103	## 00:05:32.240 --> 00:05:40.520
   104	Max Hewes: we have these pillars guiding this. These two things should be, I think, conceptually helpful to understand what is the motivation here and what are the outcomes.
```

Commentary:

- Direct file reads are where the actual interpretation happens.
- The semantic results pointed me to the transcript, but the transcript gave the real warning: do not use AI as a black box; define the pipeline before coding; make rubric/AI documentation easy to find.

## Final List Found

Instructor or course-material warnings:

| Finding | Source area | Exact quote |
|---|---|---|
| Do not blindly trust AI-generated code. | `Information/course_materials/2026-04-02_project-2-workshop-pseudocode-planning_transcript.txt:70-79` | "prevents blind trust in AI" and "The AI might output something... totally off-kilter" |
| Do not let AI output something you cannot explain. | `Information/course_materials/2026-03-31_project-2-workshop-systems-mapping_transcript.txt:61-66` | "You need to make sure that you, know what it's doing" |
| Do not jump straight into coding. Design the analysis pipeline first. | `Information/course_materials/2026-03-31_project-2-workshop-systems-mapping_transcript.txt:69-72` | "before coding... you must design the pipeline initially" |
| Do not build the analysis before checking whether the system idea makes sense. | `Information/course_materials/2026-03-31_project-2-workshop-systems-mapping_transcript.txt:69-73` | "identify if there's any key problems in your thinking or your proposed system ahead of time" |
| Keep asking engineering questions about the system, physics, assumptions, and what improves the design. | `Information/course_materials/2026-03-31_project-2-workshop-systems-mapping_transcript.txt:67-68` | "What physics governs it? What do you want to predict? What can you change? What makes it better? Are there assumptions..." |
| Do not leave assumptions hidden or logic unclear. | `Information/course_materials/2026-project-2-workshop-zoom-summaries.md:70-81` | "without introducing hidden assumptions or unclear logic" |
| Make pseudocode specific enough to include inputs, constraints, loops, calculations, outputs, and plots. | `MyWork/knowledge/runtime/prepared_sources/Information/course_materials/2026_week-12_project-2-design_systems-map_pseudocode-planning-slides.md:122-141` | "Your Pseudocode must include: Inputs/constraints... Optimization loop/parameter sweep... Calculations in order... Output generation" |
| Do not make the report hard to grade. Required items should be easy to find. | `MyWork/knowledge/runtime/prepared_sources/Information/course_materials/Project 2 Overview.md:91-98` | "These should be easy to find and define in your report" |
| Do not forget the AI documentation. It is due with the PDF. | `MyWork/knowledge/runtime/prepared_sources/Information/course_materials/Project 2 Overview.md:76-83` | "10% of the grade is the AI use documentation" and "This will be due with the PDF" |
| Do not paste AI outputs into the AI log if the template only asks for prompts and summaries. | `Information/course_materials/Project 2 AI Documentation.vtt:28-37` | "We do not need the output, just the prompt" |
| Do not leave workshop logs vague. The check-in should state goals, assumptions, scope limits, and open questions. | `Information/course_materials/Project 2 Workshop Session Logs.vtt:20-33` | "the assumptions that you are making, what you are not doing... and then open questions" |
| The technical report needs professional structure, figures, comparison/optimization, and a recommendation. | `MyWork/knowledge/runtime/prepared_sources/Information/course_materials/Project 2-1.md:7-27` | "Include an introduction, methods, results, discussion, and conclusions" and "make an engineering recommendation" |
| For Project C, the recommendation must consider operating constraints, not only cycle performance numbers. | `MyWork/knowledge/runtime/prepared_sources/Information/course_materials/Project 2-1.md:143-172` | "Recommend the most suitable cycle based on performance metrics and operating constraints" |

Project-specific warnings or mistakes flagged during the work:

| Finding | Source area | Exact quote |
|---|---|---|
| Check for factual or thermodynamic mistakes. | `MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:57-63` | "factual or thermodynamic mistakes" |
| Check for missing rubric items. | `MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:57-63` | "missing rubric items" |
| Check for hidden assumptions. | `MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:57-63` | "places where assumptions are hidden rather than stated" |
| Check for mismatches between generated outputs and written claims. | `MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:57-63` | "mismatches between code outputs and report/slide claims" |
| Check for unfinished or unprofessional work. | `MyWork/project_log/artifacts/2026-04-10_subagent-review-brief.md:57-63` | "anything that would make the project feel unfinished or unprofessional" |
| Rankine needed a clearly documented baseline if full steam-property calculations were not introduced. | `MyWork/project_log/artifacts/2026-04-10_WS9-project-c-context.md:29-35` | "for Rankine, use a clearly documented simplified baseline if a full steam-property package is not introduced" |
| CoolProp needed to be introduced clearly once it appeared in the analysis. | `MyWork/project_log/AI-prompts-log.md:169-186` | "this coolProp thing is mentioned, but not introduced" |
| Baseline values needed a reasoned first-pass explanation. | `MyWork/project_log/AI-prompts-log.md:169-186` | "go into why the numbers were chosen as a plausible first pass" |
| The thermal-efficiency equation paragraph had a visual/prose issue that needed fixing. | `MyWork/project_log/AI-prompts-log.md:169-184` | "the formula seems to cut off the pragraph mid sentance" |
| Tables had too many trailing zeros and needed formatting cleanup. | `MyWork/project_log/AI-prompts-log.md:188-202` | "Many of the tables are hard to look at because of so many trailing zeros" |
| Some report wording sounded AI-generated and needed human revision. | `MyWork/project_log/AI-prompts-log.md:177-198` | "this is classic AI slop" and "The last paragraph in the conclusion is very AI sounding" |
| The Otto-versus-Diesel recommendation needed visible uncertainty because assumptions could change the answer. | `MyWork/project_log/AI-prompts-log.md:167-193` | "Otto and Diesel stayed close enough that assumptions about integration and mission emphasis could change the answer" |
| The final package needed a review pass tied to reproducible outputs. | `MyWork/project_log/AI-prompts-log.md:163-165` | "kept the new report/presentation pipeline tied directly to the exported figures and tables" |

## What Was Useful And What Was Not

Useful:

- Specific embedding queries like "do not blindly trust AI or code output."
- Exact `rg` searches for phrases like `blind trust`, `hidden assumptions`, and `missing rubric`.
- Opening transcripts and prepared markdown exports after search.
- Separating instructor warnings from project-review warnings.

Not very useful:

- One broad query asking for every warning at once.
- Treating every ranked result as equally important.
- Trusting previews without opening the source file.
- Looking only at summaries when exact wording matters.

Best short workflow:

1. Run 3 to 5 semantic searches using different wording.
2. Run exact `rg` searches for warning words.
3. Open the strongest source files.
4. Make a final list grouped by source type.
5. Mark weak or duplicate hits instead of forcing them into the answer.
