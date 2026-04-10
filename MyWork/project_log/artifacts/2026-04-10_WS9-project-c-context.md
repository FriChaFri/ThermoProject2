# WS9 Context for Project C Code Generation

## Project frame

- Course: ME 401 Project 2
- Project direction: Project C thermodynamic cycle comparison
- Application lens: cargo or delivery drone
- Working question: which cycle gives the best balance of thermodynamic performance and practical suitability for a cargo or delivery drone?

## Cycles to compare

- Otto
- Diesel
- Brayton
- Rankine

## What this coding task needs to do

Create a single baseline Python script that compares the four cycles at one clearly stated design point for each cycle. This is not meant to be a full validated propulsion design model. It is a first-pass engineering screening tool that supports the later report and recommendation.

## Outputs required from the script

- thermal efficiency for each cycle
- one additional comparable metric such as net specific work
- a saved results table
- at least one clean comparison figure
- a short recommendation that considers both thermodynamic results and practical drone-fit notes

## Assumptions and scope limits

- keep the model idealized and transparent
- place all assumptions and constants at the top of the script
- use standard engineering relations for ideal Otto, Diesel, and Brayton cycles
- for Rankine, use a clearly documented simplified baseline if a full steam-property package is not introduced
- make the outputs reusable in the final report

## Alignment with earlier workshop work

- WS7 established the project flow from assumptions to calculations to outputs and recommendation
- WS8 established the pseudocode structure for defining assumptions, evaluating each cycle, generating figures, and choosing a recommendation
- WS9 should now turn that planned workflow into a real computational artifact and document the AI-assisted coding process clearly
