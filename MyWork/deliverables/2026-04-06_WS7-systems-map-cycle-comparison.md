# WS7 Systems Map: Thermodynamic Cycle Comparison for a Cargo/Delivery Drone

## Assignment Prompt

Turn in a screenshot, picture, or document that shows your systems map completed in class.

## Project Scope

- Project C: thermodynamic cycle comparison
- Application: cargo or delivery drone
- Cycles compared: Otto, Diesel, Brayton, Rankine
- Main goal: recommend the most suitable cycle for the chosen application

## Systems Map

```mermaid
flowchart TD
    A[Project Goal<br/>Compare Otto, Diesel, Brayton, and Rankine cycles<br/>for a cargo or delivery drone] --> B[Define application context<br/>drone mission, power needs, payload expectations]
    A --> C[Define engineering question<br/>Which cycle is the best fit for the drone application?]

    B --> D[Define assumptions and constraints]
    C --> D

    D --> D1[Ideal-cycle comparison basis]
    D --> D2[Working fluid choice or simplification]
    D --> D3[Operating temperature and pressure ranges]
    D --> D4[Practical constraints<br/>weight, size, complexity, usefulness]
    D --> D5[Comparison metrics<br/>efficiency, power output, heat input, operating range]

    D --> E[Collect required physics and equations]
    E --> E1[Thermodynamic state relations]
    E --> E2[Cycle-specific ideal efficiency relations]
    E --> E3[Heat input and heat rejection]
    E --> E4[Net work / power output relations]
    E --> E5[Temperature-pressure-volume relationships]

    E --> F[Build cycle analysis modules]
    F --> F1[Otto cycle module]
    F --> F2[Diesel cycle module]
    F --> F3[Brayton cycle module]
    F --> F4[Rankine cycle module]

    F1 --> G[Compute outputs for each cycle]
    F2 --> G
    F3 --> G
    F4 --> G

    G --> G1[Efficiency]
    G --> G2[Heat input]
    G --> G3[Net work or power output]
    G --> G4[Operating range notes]
    G --> G5[Application fit notes]

    G --> H[Store results in comparison table]
    H --> I[Generate figures]
    I --> I1[Figure 1: cycle efficiency comparison]
    I --> I2[Figure 2: power output or heat input comparison]
    I --> I3[Figure 3: engineering tradeoff summary for drone use]

    I --> J[Interpret tradeoffs]
    J --> J1[Which cycle is most efficient?]
    J --> J2[Which cycle best matches drone constraints?]
    J --> J3[Which cycle has the clearest practical disadvantages?]

    J --> K[Final recommendation]
    K --> K1[Recommend best cycle for drone application]
    K --> K2[State key assumptions and limitations]
    K --> K3[Identify future work or extensions]
```

## Text Version of the Same Map

This section gives a plain-language version in case the diagram is copied into a different format or redrawn by hand.

1. Start with the project goal: compare Otto, Diesel, Brayton, and Rankine cycles for a cargo or delivery drone.
2. Define the engineering question: which cycle is the best fit for that application?
3. Define the application context: what matters for a drone, such as power needs, payload, practicality, and system usefulness.
4. Define assumptions and constraints:
   - ideal-cycle comparison basis
   - operating temperature and pressure ranges
   - any working-fluid simplifications
   - practical limits such as weight, size, and complexity
5. Identify the required physics and equations:
   - thermodynamic property relations
   - cycle efficiency equations
   - heat input and rejection
   - work or power output
   - operating temperature and pressure relationships
6. Build one analysis branch for each cycle:
   - Otto
   - Diesel
   - Brayton
   - Rankine
7. Compute comparable outputs for each cycle:
   - efficiency
   - heat input
   - net work or power output
   - operating range notes
   - practical fit for a drone
8. Store all results in a common comparison table.
9. Generate figures that make the comparison visible.
10. Interpret the tradeoffs across the four cycles.
11. Recommend the best cycle for the drone application.
12. Record limitations and future work.

## Why This Matches the Zoom Workshop Instructions

This systems map follows the March 31 workshop guidance that the map should show:

- the whole project, not just one equation chain
- the inputs and outputs
- the relationships between parts of the system
- the physics and equations involved
- the information flow, including what must be computed before later steps

It also leaves a clear structure for the April 2 pseudocode assignment, because the later pseudocode can map directly onto these sections:

- inputs and constraints
- cycle modules
- calculations in order
- stored results
- figures
- recommendation logic

## Source Grounding

This document is based on the following recorded course materials and notes:

- `Information/course_materials/2026-03-31_project-2-workshop-systems-mapping_transcript.txt`
- `Information/course_materials/2026-04-02_project-2-workshop-pseudocode-planning_transcript.txt`
- `Information/course_materials/2026-03-31_ws7-systems-map-submission-prompt.txt`
- `MyWork/meta/project-2-planning.txt`
- `MyWork/meta/2026-04-06_ws7-ws8-assignment-plan.md`

## Submission Note

For WS7, this file can be submitted directly as the required document, or the systems map above can be screenshotted and submitted as an image or PDF.
