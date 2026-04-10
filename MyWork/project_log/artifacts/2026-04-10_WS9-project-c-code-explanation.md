# WS9 Code Explanation

`2026-04-10_ws9_cycle_comparison.py` is a baseline screening model for the Project C thermodynamic cycle comparison. It evaluates Otto, Diesel, Brayton, and Rankine cycles for the cargo or delivery drone application using one clearly stated baseline case per cycle, then turns those calculations into reusable outputs for the report.

The script begins by defining common air-standard properties, cycle-specific assumptions, practical-fit notes, plotting colors, and output paths. It then evaluates each cycle in a separate function:

- Otto uses the ideal spark-ignition relation set with a chosen compression ratio and imposed heat addition.
- Diesel uses an ideal compression-ignition model with a compression ratio and cutoff ratio.
- Brayton uses an ideal gas-turbine model with a pressure ratio and turbine inlet temperature.
- Rankine uses a simplified steam-cycle baseline anchored to approximate steam-table values so the script stays lightweight and reproducible.

After computing thermal efficiency, heat added, and net specific work for each cycle, the script assembles the results into a pandas table. It adds practical drone-fit notes and computes a blended recommendation score that combines:

- normalized thermal efficiency
- capped specific-work usefulness
- practical-fit score

That scoring approach keeps the recommendation from being driven only by the simplified Rankine specific-work value, which would otherwise overstate its usefulness for a drone platform.

Finally, the script saves:

- a CSV results table
- a JSON export with assumptions and results
- a polished two-panel comparison figure in both PNG and SVG formats

It also prints a concise terminal summary and names the selected recommendation. In the current baseline configuration, the script recommends the Diesel cycle because it delivers the strongest efficiency result in the comparison while still maintaining enough practical fit to outperform the more aircraft-oriented but less efficient Brayton case and the heavier Rankine configuration.
