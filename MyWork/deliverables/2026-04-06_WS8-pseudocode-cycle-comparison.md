# WS8 Pseudocode: Thermodynamic Cycle Comparison for a Cargo/Delivery Drone

## Assignment Purpose

This pseudocode describes the analysis steps for Project C in plain language.

It is written to match the workshop guidance for WS8:

- explain the algorithm step by step in plain language
- connect the pseudocode back to the systems map
- include inputs and constraints
- include calculations in order
- include output generation
- make the workflow detailed enough that AI-generated code can be checked instead of blindly trusted

## Connection to the WS7 Systems Map

This pseudocode follows the same logic as the current WS7 systems map:

1. Application requirements
2. Cycle parameters and assumptions
3. State calculations for each cycle
4. Heat and work analysis
5. Comparison outputs
6. Suitability decision

## Main Goal

Compare Otto, Diesel, Brayton, and Rankine cycles for a cargo/delivery drone application and recommend the most suitable cycle using ideal-cycle analysis plus a short practical discussion of drone constraints.

## Inputs and Constraints

- application = cargo or delivery drone
- cycles_to_compare = Otto, Diesel, Brayton, Rankine
- analysis_level = ideal-cycle comparison, not a full real-engine design
- comparison_metrics = efficiency, heat input, net work or power output, operating range, practical suitability
- practical_constraints = weight, size, complexity, likely usefulness for a drone platform
- working-fluid assumptions for each cycle must be defined before calculations begin
- operating temperature and pressure assumptions for each cycle must be defined before calculations begin
- if a parameter sweep is used, the swept parameters must be chosen before looping

## Planned Outputs

- table of assumptions for each cycle
- calculated efficiency for each cycle
- calculated heat input and net work or power output for each cycle
- short notes on practical drone fit for each cycle
- 2 to 3 comparison figures or plots
- final recommendation for the best cycle for the application

## Pseudocode

### Module 1: Define project setup

1. Start the analysis.
2. Define the project application as cargo/delivery drone.
3. Define the four cycles to compare: Otto, Diesel, Brayton, Rankine.
4. Define the main engineering question:
   Which cycle gives the best combination of thermodynamic performance and practical suitability for a cargo/delivery drone?
5. Create a place to store assumptions, calculated values, figure data, and final notes.

### Module 2: Define assumptions and comparison basis

1. For each cycle, define the ideal-cycle assumptions that will be used.
2. For each cycle, define the working fluid or simplified fluid model.
3. For each cycle, define the required input parameters.
4. For each cycle, define the operating temperature and pressure assumptions.
5. If compression ratio, cutoff ratio, pressure ratio, or boiler/condenser conditions will be varied, define those parameter arrays now.
6. Define a common comparison basis so the four cycles can be compared fairly.
7. Record all assumptions in an assumptions table before running calculations.

### Module 3: Initialize data structures

1. Create an empty results table with one section for each cycle.
2. Create an empty figure-data table for later plotting.
3. Create an empty comparison summary for practical drone-fit notes.
4. Create a list of the final outputs that must be generated at the end.

### Module 4: Loop through each cycle

1. FOR each cycle in cycles_to_compare:
2. Read that cycle's assumptions and input parameters.
3. Determine whether that cycle will be evaluated at a single baseline point or across a parameter sweep.
4. IF that cycle uses a parameter sweep:
5. Create the array of parameter values for that cycle.
6. FOR each parameter value:
7. Compute the thermodynamic state points for the cycle.
8. Compute the heat added and heat rejected.
9. Compute the net work.
10. Compute the thermal efficiency.
11. Compute any estimated power output or operating-range metric being used for comparison.
12. Store the results for that parameter value.
13. END loop over parameter values.
14. ELSE:
15. Compute the thermodynamic state points for the baseline case.
16. Compute heat added and heat rejected.
17. Compute net work.
18. Compute thermal efficiency.
19. Compute estimated power output or operating-range metric.
20. Store the baseline result.
21. END IF.
22. Add the cycle results to the master results table.
23. END loop over cycles.

### Module 5: Cycle-specific calculation logic

#### Otto cycle branch

1. Read Otto-cycle inputs such as compression ratio and temperature assumptions.
2. Compute the state points for the ideal Otto cycle.
3. Apply the governing ideal Otto relations.
4. Compute heat input, heat rejection, net work, and efficiency.
5. Store Otto results in the results table.

#### Diesel cycle branch

1. Read Diesel-cycle inputs such as compression ratio, cutoff ratio, and temperature assumptions.
2. Compute the state points for the ideal Diesel cycle.
3. Apply the governing ideal Diesel relations.
4. Compute heat input, heat rejection, net work, and efficiency.
5. Store Diesel results in the results table.

#### Brayton cycle branch

1. Read Brayton-cycle inputs such as pressure ratio and turbine inlet assumptions.
2. Compute the state points for the ideal Brayton cycle.
3. Apply the governing ideal Brayton relations.
4. Compute compressor work, turbine work, net work, heat input, and efficiency.
5. Store Brayton results in the results table.

#### Rankine cycle branch

1. Read Rankine-cycle inputs such as boiler pressure, condenser pressure, and turbine inlet assumptions.
2. Compute the state points for the ideal Rankine cycle.
3. Apply the governing ideal Rankine relations.
4. Compute pump work, turbine work, heat input, net work, and efficiency.
5. Store Rankine results in the results table.

### Module 6: Practical suitability check

1. After thermodynamic calculations are complete, review each cycle from a drone-application perspective.
2. For each cycle, write short notes on:
   - likely system weight or size implications
   - likely mechanical complexity
   - likely usefulness for a drone propulsion or power system
   - any obvious practical disadvantages
3. Store these notes in the comparison summary.
4. Do not replace the thermodynamic results with opinion; use the practical notes only as an additional decision layer.

### Module 7: Generate figures

1. Decide which figures best answer the project question.
2. Generate Figure 1: efficiency comparison across the four cycles.
3. Generate Figure 2: heat input or net work / power comparison across the four cycles.
4. If parameter sweeps are used, generate Figure 3 showing how the most important metric changes with the swept parameter.
5. Save all figure data in a form that can be reused for the report.

### Module 8: Compare cycles and choose a recommendation

1. Review the results table and figures.
2. Compare the four cycles using the selected comparison metrics.
3. Identify which cycle has the highest thermodynamic efficiency.
4. Identify which cycle gives the most useful power or operating behavior for the drone application.
5. Identify which cycle has the strongest practical disadvantages.
6. Balance performance results against practical drone constraints.
7. Select the best overall cycle for the cargo/delivery drone application.
8. Write a short explanation of why it is recommended.

### Module 9: Final output package

1. Export the assumptions table.
2. Export the final results table.
3. Export the comparison figures.
4. Export the final recommendation summary.
5. Save enough detail that the report can reuse the outputs directly.

## Short Algorithm Summary

1. Define assumptions and comparison rules.
2. Compute ideal-cycle results for Otto, Diesel, Brayton, and Rankine.
3. Store efficiencies, heat/work values, and practical notes.
4. Generate comparison figures.
5. Recommend the best cycle for the drone application.

## Why This Fits WS8

This pseudocode follows the workshop guidance because it:

- uses plain language rather than code syntax
- breaks the work into very small sequential steps
- includes inputs and constraints
- includes calculations in order
- includes result storage and figure planning
- connects directly to the existing WS7 systems map
