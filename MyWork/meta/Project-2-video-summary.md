# Project 2 Video Summary

This file consolidates the key information from the five Project 2 videos and their transcripts. It is meant to be a quick reference for project planning, documentation, analysis scope, and deliverable expectations.

## Overall Theme

Across all five videos, the instructor emphasizes that Project 2 is not only about producing a final result. It is also about demonstrating disciplined engineering process, systems comprehension, ethical AI use, and documentation that makes the work understandable to someone else.

The strongest recurring expectations are:

- choose a real thermal-fluid problem that the team actually cares about
- narrow the project to a tractable engineering question
- make assumptions, constraints, and governing equations visible
- document the workflow clearly enough for handoff or continuation
- use AI as a traceable support tool, not as a substitute for engineering judgment
- treat iteration as a normal part of the engineering process

## 1. Project 2 Overview

This video frames the project as an open-ended applied thermal-fluid systems analysis assignment. The instructor highlights student choice, engineering thinking, process documentation, system mapping, and iteration as the core pillars.

### Main points

- The project should address a real-world thermal-fluid problem.
- The team should choose a topic direction that is genuinely interesting to them.
- The work should demonstrate competence with coding, AI use, systems documentation, and engineering reasoning.
- System comprehension comes first. The project should clearly show how the system works before presenting conclusions.
- Design choices should be documented clearly enough that another engineer could understand and continue the work.
- Iteration is expected. Rough drafts, revised maps, and evolving models are part of good engineering practice.
- The project document includes three broad micro-project areas:
  - hydrothermal carbonization
  - power cycle comparison
  - wastewater treatment and cogeneration
- Teams can work creatively within those areas as long as the analysis remains relevant and grounded.
- A technical report is a required deliverable.
- Presentations occur after the workshop sequence.
- In-class time is helpful, but meaningful work outside class will still be necessary.
- The instructor's example project took just over 22 hours to produce a meaningful result.
- AI-use documentation is worth 10% of the grade.
- The AI log must be submitted with the final PDF.
- The AI log cannot be submitted later as a separate follow-up.

### Practical implications

- Start with system framing, not calculations.
- Organize the report so rubric items are easy to find.
- Budget time for revision and out-of-class work.

## 2. Project 2 AI Documentation

This video explains the AI documentation requirement. The AI log is meant to record how generative AI supported the engineering workflow, especially in structuring system maps, clarifying analysis processes, and documenting decisions.

### Main points

- Use the provided Markdown AI response template.
- Keep one AI documentation file for the whole project.
- Add repeated dated entries over time rather than creating many separate files.
- For each entry, record:
  - the date
  - the context of the interaction
  - the model used
  - the prompts used
  - a brief summary of what came from the interaction
- AI outputs do not need to be pasted into the log.
- If the model changes, note the change and continue logging prompts.
- One entry can contain several prompts under one shared context.
- The process should be lightweight, not long-winded.
- The purpose is ethical, professional, traceable AI use in engineering.
- The instructor also frames this as a skill that could be shown to employers.

### Practical implications

- Maintain the AI log continuously instead of reconstructing it later.
- Use AI for structure, drafting, explanation, planning, and workflow support, but keep engineering judgment with the team.
- In summaries, note what the AI helped with and what the team independently verified.

## 3. Project 2 Workshop Session Logs

This video explains the workshop ticket system. The session log is both an attendance mechanism and a project-management tool.

### Main points

- Each workshop is mandatory.
- Each workshop uses one Markdown session ticket.
- The ticket has two sections:
  - check-in at the beginning
  - check-out at the end
- Check-in should include:
  - the session goal
  - an estimate of what will be done
  - estimated time
  - assumptions
  - what is out of scope for the session
  - open questions to investigate
- Check-out should include:
  - actual time spent versus expected time
  - total time spent
  - a short summary of what happened
  - what was interesting or notable
  - what should be started next time
- Markdown is used because it is simple to edit and renders cleanly.
- Submitting the completed session log is how attendance points are earned.

### Practical implications

- Treat workshop logs as part of the engineering record, not just administrative paperwork.
- Use them to maintain continuity between work sessions and reduce rework.
- Write check-ins and check-outs clearly enough that the next session can start quickly.

## 4. Example Project Explanation

This video explains the instructor's own example project. The example used hydrothermal carbonization for disaster-relief waste management via airship delivery, but the important lesson is the analysis structure rather than the specific topic.

### Main points

- Start with an interesting application, but narrow the project to one central engineering question.
- In the example, the central question was energy accounting and whether the system could be energy self-sufficient.
- Define the governing equations explicitly.
- Build conceptual maps for logistics, heat transfer, fluid mechanics, constraints, and module interfaces.
- Organize the work into modules with defined inputs, outputs, and assumptions.
- Make assumptions visible, especially when the analysis is highly assumption-dependent.
- Constraints should be explicit and categorized.
- Safety can be part of the engineering framing, especially for high-pressure systems.
- Results should reveal a threshold, tipping point, or useful tradeoff rather than only raw calculations.
- Parametric analysis is valuable. The example varied moisture content, reaction time, vessel radius, and temperature.
- It is acceptable to show branches that were planned but not fully implemented, as long as they are clearly identified.
- The presentation may also include a summary of how Project 1 connects to Project 2.

### Practical implications

- Pick one main quantitative question early.
- Use modular analysis so the calculations are easy to trace and revise.
- Show future extensions explicitly instead of leaving them vague.

## 5. Max Hewes Zoom Meeting

This was presented as a bonus workflow video. It is not a formal requirements video, but it gives the clearest view of the instructor's preferred process.

### Main points

- Strong project outcomes come from front-loading the engineering thinking.
- The suggested workflow is:
  - project objectives
  - concept map
  - analysis map
  - system map
  - computational modules
  - pseudocode
  - code
  - report and presentation
- Do not jump straight to coding.
- Build concept and analysis maps first so the code has a defined purpose.
- Make equations, assumptions, constraints, inputs, and outputs explicit before implementation.
- Keep research artifacts as you go rather than relying on memory later.
- Good documentation can be reused directly in the report and presentation.
- The instructor found that most of the total project time went into defining the structure and documenting the process, while final coding and deliverable assembly were much faster.
- AI worked best after the engineering context had already been defined.
- Tools mentioned positively included `draw.io`, `Miro`, Markdown logs, VS Code, GitHub, and an OpenScapes-inspired project structure.

### Practical implications

- Treat documentation as the raw material for the final deliverables.
- Build the report and presentation incrementally by saving diagrams, notes, and assumptions as you work.
- Use AI after defining modules and expectations, not before.

## Most Important Cross-Video Takeaways

If the five videos are compressed into one working strategy, it would be this:

1. Choose a thermal-fluid topic your team cares about.
2. Narrow early to one central analysis question.
3. Build a system map, assumptions list, and module structure before coding.
4. Maintain the AI log and workshop logs continuously.
5. Make every major decision traceable.
6. Use plots and results that show thresholds, sensitivities, or tradeoffs.
7. Organize the report so required elements are easy to find.
8. Treat documentation as part of the engineering work, not as extra work.

## Remaining Ambiguities To Verify

The videos are very helpful, but they do not answer everything. These points should still be checked against the written assignment materials:

- exact rubric breakdown beyond the 10% AI documentation component
- final report formatting requirements
- final presentation expectations
- whether logs are individual or shared by team
- whether a Project 1 linkage is required or only encouraged
- exact file and template naming expectations
